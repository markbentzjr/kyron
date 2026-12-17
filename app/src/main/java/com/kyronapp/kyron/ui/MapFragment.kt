package com.kyronapp.kyron.ui

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Typeface
import android.graphics.drawable.BitmapDrawable
import android.location.Location
import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.Button
import android.widget.ImageButton
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.core.content.ContextCompat
import androidx.fragment.app.Fragment
import com.kyronapp.kyron.KyronApplication
import com.kyronapp.kyron.MainActivity
import com.kyronapp.kyron.R
import com.kyronapp.kyron.data.ExploreState
import com.kyronapp.kyron.data.NationalCoverage
import com.kyronapp.kyron.data.Place
import com.kyronapp.kyron.data.Regions
import com.kyronapp.kyron.source.SourceRegistry
import com.kyronapp.kyron.data.WhySummary
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch
import org.osmdroid.events.DelayedMapListener
import org.osmdroid.events.MapListener
import org.osmdroid.events.ScrollEvent
import org.osmdroid.events.ZoomEvent
import org.osmdroid.util.GeoPoint
import org.osmdroid.views.MapView
import org.osmdroid.views.overlay.Marker

/**
 * Map (LF-3, Presentation Spec section 3): viewport-based loading with
 * screen-space clustering, replacing the old home-anchored scan-and-truncate-500.
 *
 *  - The catalog is queried by the VISIBLE bounding box (SQLite lat/lng
 *    index), never scanned whole; queries re-run on camera idle only.
 *  - Only places with a real, accepted address-level geocode are pinned
 *    (LF-1). Places without one stay in Browse/detail with address text —
 *    no centroid ever poses as a restaurant again.
 *  - Pins cluster by projected screen-space distance; cluster badges
 *    show the count and remain selectable when zoom cannot separate them.
 *  - One tap on a pin opens the bottom-sheet place card (Spec 4.1 Peek);
 *    the Browse search (ExploreState) filters the map too — one query
 *    drives both surfaces.
 */
class MapFragment : Fragment() {

    private lateinit var app: KyronApplication
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main)
    private var mapView: MapView? = null
    private var statusView: TextView? = null
    private var viewportEmpty = false
    // Region-wide pin extent/count — cached per region switch for the
    // one-time fit to data and the unmapped-region Browse fallback.
    private var regionCache: com.kyronapp.kyron.data.db.RegionPinInfo? = null
    private var sheet: View? = null
    private var selected: Place? = null
    private var deviceLocation: Location? = null
    private var viewportJob: Job? = null
    private var currentFilter = ExploreState.current()
    private var filterRegionId: String? = null
    private val iconCache = HashMap<String, BitmapDrawable>()

    companion object {
        /** Hard overlay cap (Spec 3.1); clustering tightens before this bites. */
        private const val MAX_OVERLAYS = 400
        private const val MIN_PIN_SPACING_PX = 176f
    }

    override fun onCreateView(inflater: LayoutInflater, container: ViewGroup?, savedInstanceState: Bundle?): View {
        app = requireActivity().application as KyronApplication
        deviceLocation = (activity as? MainActivity)?.currentDeviceLocation
            ?.takeIf { MapLocationPolicy.isUsable(it.latitude, it.longitude) }
        val v = inflater.inflate(R.layout.fragment_map, container, false)
        statusView = v.findViewById(R.id.map_status)
        v.findViewById<View>(R.id.map_device_location_legend_item).visibility =
            if (deviceLocation == null) View.GONE else View.VISIBLE
        sheet = v.findViewById(R.id.place_sheet)
        val mv = v.findViewById<MapView>(R.id.map)
        mapView = mv
        // Esri World Light Gray Canvas — flat, desaturated basemap that
        // keeps score-colored pills as the visual focus (MAPNIK's dense
        // colors fight the markers). Free, key-free; Esri orders tile
        // URLs z/y/x unlike osmdroid's z/x/y, hence YXTileSource.
        mv.setTileSource(YXTileSource(
            "Esri.LightGrayCanvas", 0, 19, 256, "",
            arrayOf(
                "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Light_Gray_Base/MapServer/tile/"
            ),
            "Esri, HERE, Garmin, © OpenStreetMap contributors"
        ))
        mv.setMultiTouchControls(true)
        // The dedicated +/− FABs replace osmdroid's transient built-ins.
        mv.zoomController.setVisibility(
            org.osmdroid.views.CustomZoomButtonsController.Visibility.NEVER
        )
        // Initial camera: home point when it sits inside the ACTIVE region;
        // otherwise anchor on the region itself (a region may have switched
        // while this fragment was not alive, e.g. a Coverage download).
        val initInfo = app.regions.activeInfo()
        val homeInInit = app.prefs.homeLat in (initInfo.centerLat - 6)..(initInfo.centerLat + 6) &&
            app.prefs.homeLng in (initInfo.centerLng - 7)..(initInfo.centerLng + 7)
        mv.controller.setZoom(if (homeInInit) 11.0 else 8.0)
        mv.controller.setCenter(
            if (homeInInit) GeoPoint(app.prefs.homeLat, app.prefs.homeLng)
            else GeoPoint(initInfo.centerLat, initInfo.centerLng)
        )
        mv.addMapListener(DelayedMapListener(object : MapListener {
            override fun onScroll(event: ScrollEvent?): Boolean { refreshViewport(); return true }
            override fun onZoom(event: ZoomEvent?): Boolean { refreshViewport(); return true }
        }, 250L))

        // Tap on empty map (not a pin) dismisses the place card.
        mv.overlays.add(0, org.osmdroid.views.overlay.MapEventsOverlay(
            object : org.osmdroid.events.MapEventsReceiver {
                override fun singleTapConfirmedHelper(p: GeoPoint?): Boolean {
                    if (sheet?.visibility == View.VISIBLE) { hideSheet(); return true }
                    return false
                }
                override fun longPressHelper(p: GeoPoint?): Boolean = false
            }
        ))

        v.findViewById<ImageButton>(R.id.sheet_close).setOnClickListener { hideSheet() }
        // Drag the handle down to dismiss — springs back under the
        // threshold, dismisses past it.
        sheet?.findViewById<View>(R.id.sheet_handle)?.let { handle ->
            var downY = 0f
            var dragging = false
            handle.setOnTouchListener { _, ev ->
                val s = sheet ?: return@setOnTouchListener false
                when (ev.action) {
                    android.view.MotionEvent.ACTION_DOWN -> {
                        downY = ev.rawY
                        dragging = true
                        s.animate().cancel()
                        true
                    }
                    android.view.MotionEvent.ACTION_MOVE -> {
                        if (dragging) {
                            s.translationY = (ev.rawY - downY).coerceAtLeast(0f)
                        }
                        true
                    }
                    android.view.MotionEvent.ACTION_UP, android.view.MotionEvent.ACTION_CANCEL -> {
                        val dy = ev.rawY - downY
                        dragging = false
                        if (ev.action == android.view.MotionEvent.ACTION_UP && dy > 120f) {
                            hideSheet()
                        } else {
                            s.animate().translationY(0f).setDuration(180).start()
                        }
                        true
                    }
                    else -> false
                }
            }
        }
        v.findViewById<View>(R.id.map_locate).setOnClickListener {
            val host = activity as? MainActivity ?: return@setOnClickListener
            val regionId = app.regions.activeRegionId()
            host.requestDeviceLocation { location ->
                if (!isAdded || mapView !== mv) return@requestDeviceLocation
                deviceLocation = location?.takeIf {
                    MapLocationPolicy.isUsable(it.latitude, it.longitude)
                }
                v.findViewById<View>(R.id.map_device_location_legend_item).visibility =
                    if (deviceLocation == null) View.GONE else View.VISIBLE
                mv.overlays.removeAll(
                    mv.overlays.filterIsInstance<Marker>().filter { it.id == "__device_location__" }
                )
                val currentLocation = deviceLocation
                if (currentLocation == null) {
                    Toast.makeText(
                        requireContext(),
                        if (host.hasForegroundLocationPermission()) {
                            R.string.map_location_unavailable
                        } else {
                            R.string.map_location_permission_denied
                        },
                        Toast.LENGTH_SHORT
                    ).show()
                } else {
                    fittedRegions.add(regionId)
                    mv.overlays.add(deviceLocationMarker(mv, currentLocation))
                    mv.controller.setZoom(13.0)
                    mv.controller.animateTo(
                        GeoPoint(currentLocation.latitude, currentLocation.longitude)
                    )
                }
                mv.invalidate()
            }
        }
        v.findViewById<View>(R.id.map_zoom_in).setOnClickListener {
            mv.controller.zoomIn()
        }
        v.findViewById<View>(R.id.map_zoom_out).setOnClickListener {
            mv.controller.zoomOut()
        }
        v.findViewById<Button>(R.id.sheet_open).setOnClickListener {
            selected?.let { (activity as? MainActivity)?.openPlace(it.id) }
        }
        v.findViewById<Button>(R.id.sheet_fav).setOnClickListener {
            val p = selected ?: return@setOnClickListener
            val now = app.prefs.toggleFavorite(p.id)
            bindSheetFav(p)
            Toast.makeText(
                requireContext(),
                if (now) "Watching ${p.name} — you'll be alerted on new scores" else "Stopped watching ${p.name}",
                Toast.LENGTH_SHORT
            ).show()
        }

        // FAB column + status pill entrance — staggered rise so the
        // controls feel like they arrive, not pop.
        listOf(R.id.map_zoom_in, R.id.map_zoom_out, R.id.map_locate)
            .forEachIndexed { i, id ->
                v.findViewById<View>(id)?.let { fab ->
                    fab.alpha = 0f
                    fab.translationY = 40f
                    fab.scaleX = 0.6f; fab.scaleY = 0.6f
                    fab.animate().alpha(1f).translationY(0f)
                        .scaleX(1f).scaleY(1f)
                        .setStartDelay(120L + i * 70L)
                        .setDuration(340)
                        .setInterpolator(
                            android.view.animation.OvershootInterpolator(1.8f)
                        ).start()
                }
            }
        statusView?.let { sv ->
            // Empty state → the pill is a door into Browse, where the same
            // places are always listed even without mappable coordinates.
            sv.setOnClickListener {
                if (viewportEmpty) (activity as? MainActivity)?.selectTab(1)
            }
            sv.translationY = -sv.height.toFloat() - 24f
            sv.alpha = 0f
            sv.animate().translationY(0f).alpha(1f)
                .setStartDelay(80).setDuration(300)
                .setInterpolator(android.view.animation.DecelerateInterpolator())
                .start()
        }

        scope.launch {
            ExploreState.query.collect { q ->
                currentFilter = q
                refreshViewport()
            }
        }
        // LF-4: the map is scoped to the active region. On a region
        // switch, fly to where the region's pins actually are (fit the
        // data extent) — falling back to the region center when it has
        // no mappable places.
        scope.launch {
            var lastRegion: String? = null
            app.regions.activeRegion.collect { regionId ->
                if (lastRegion != null && lastRegion != regionId) {
                    regionCache = null
                    val pinInfo = app.repository.regionBounds(regionId)
                    regionCache = pinInfo
                    val c = mv.controller
                    val ext = pinInfo.bounds
                    if (ext != null) {
                        val r = ext
                        val center = mv.mapCenter
                        val inData = center.latitude in r.bottom.toDouble()..r.top.toDouble() &&
                            center.longitude in r.left.toDouble()..r.right.toDouble()
                        if (!inData) {
                            // ±1.5° around the pin extent, not the region
                            // centroid — neighbouring regions' centres are
                            // only ~3° apart, so a coarse box can strand
                            // the camera on the wrong state entirely.
                            val pad = 1.5f
                            val bb = org.osmdroid.util.BoundingBox(
                                (r.top + pad).toDouble(), (r.right + pad).toDouble(),
                                (r.bottom - pad).toDouble(), (r.left - pad).toDouble()
                            )
                            c.setZoom(7.0)
                            mv.post { mv.zoomToBoundingBox(bb, true) }
                        }
                    } else {
                        val info = app.regions.activeInfo()
                        val center = mv.mapCenter
                        val inRegion = center.latitude in (info.centerLat - 1.5)..(info.centerLat + 1.5) &&
                            center.longitude in (info.centerLng - 1.5)..(info.centerLng + 1.5)
                        if (!inRegion) {
                            val homeInRegion = app.prefs.homeLat in (info.centerLat - 6)..(info.centerLat + 6) &&
                                app.prefs.homeLng in (info.centerLng - 7)..(info.centerLng + 7)
                            c.setZoom(8.0)
                            c.animateTo(
                                if (homeInRegion) GeoPoint(app.prefs.homeLat, app.prefs.homeLng)
                                else GeoPoint(info.centerLat, info.centerLng)
                            )
                        }
                    }
                    hideSheet()
                }
                lastRegion = regionId
                refreshViewport()
            }
        }
        scope.launch {
            app.repository.load()
            refreshViewport()
        }
        return v
    }

    // ------------------------------------------------------------- viewport

    private fun refreshViewport() {
        val mv = mapView ?: return
        val box = mv.boundingBox ?: return
        viewportJob?.cancel()
        viewportJob = scope.launch {
            val places = app.repository.placesInBounds(
                box.latSouth, box.latNorth, box.lonWest, box.lonEast, limit = 6000,
                regionId = app.regions.activeRegionId()
            )
            // ExploreState is shared and region-blind: a county/band
            // chosen under another region must not filter this region's
            // map (it would read as an empty state). Browse republishes a
            // reset query when it binds the new region.
            val rid = app.regions.activeRegionId()
            if (rid != filterRegionId) {
                filterRegionId = rid
                currentFilter = currentFilter.copy(county = null, band = "All scores")
            }
            if (regionCache == null) regionCache = app.repository.regionBounds(rid)
            val filtered = applyFilter(places)
            render(filtered)
            // If the camera is sitting somewhere with zero pins but the
            // region DOES have mapped places, fly the camera to them once
            // per region — this is what turns "empty map" into "data".
            if (filtered.isEmpty() && (regionCache?.mapped ?: 0) > 0 &&
                fittedRegions.add(rid)
            ) {
                val r = regionCache!!.bounds!!
                val pad = 0.6f
                mv.post {
                    mv.zoomToBoundingBox(
                        org.osmdroid.util.BoundingBox(
                            (r.top + pad).toDouble(), (r.right + pad).toDouble(),
                            (r.bottom - pad).toDouble(), (r.left - pad).toDouble()
                        ),
                        true
                    )
                }
            }
            updateEmptyCard(filtered.isEmpty() && regionCache != null)
        }
    }

    private val fittedRegions = mutableSetOf<String>()

    /** Only an unmapped region gets a Browse fallback; mapped regions stay map-only. */
    private fun updateEmptyCard(show: Boolean) {
        val card = view?.findViewById<View>(R.id.map_empty_card) ?: return
        if (!show) {
            card.visibility = View.GONE
            return
        }
        // Don't fight the place sheet for the same visual space.
        if (sheet?.visibility == View.VISIBLE) {
            card.visibility = View.GONE
            return
        }
        val info = app.regions.activeInfo()
        val text = card.findViewById<TextView>(R.id.map_empty_text)
        val action = card.findViewById<android.widget.Button>(R.id.map_empty_action)
        val mapped = regionCache?.mapped ?: 0
        val total = regionCache?.total ?: 0
        if (!MapEmptyStatePolicy.shouldShowBrowseFallback(mapped)) {
            card.visibility = View.GONE
            return
        }
        text.text = if (total > 0) {
            "${info.displayName} places aren't mapped yet\n${String.format("%,d", total)} stay listed in Browse."
        } else {
            "No places loaded for ${info.displayName} yet"
        }
        action.text = "Open Browse"
        action.setOnClickListener {
            // Browse is tab index 1 in MainActivity's tab bar.
            (activity as? MainActivity)?.selectTab(1)
        }
        if (card.visibility != View.VISIBLE) {
            card.alpha = 0f
            card.scaleX = 0.9f
            card.scaleY = 0.9f
            card.visibility = View.VISIBLE
            card.animate().alpha(1f).scaleX(1f).scaleY(1f)
                .setDuration(300)
                .setInterpolator(android.view.animation.OvershootInterpolator(0.8f))
                .start()
        }
    }

    /** The unified Explore query (Spec priority 1) filters the map too.
     *  LF-N: score bands are interpreted in the ACTIVE REGION's own
     *  result model — a penalty-scale region gets demerit ranges, a
     *  disposition region gets no numeric bands at all, and the
     *  NO_SCORE sentinel never falls into a band in any model. */
    private fun applyFilter(places: List<Place>): List<Place> {
        val q = currentFilter
        // LF-N hardening: bands resolve in the region's registry model
        // (per-source semantics live in the registry), never from the
        // legacy two-value mapping alone.
        val states = com.kyronapp.kyron.data.NationalCoverage.cached()
            ?: runCatching {
                com.kyronapp.kyron.data.NationalCoverage.load(requireContext())
            }.getOrDefault(emptyList())
        val model = com.kyronapp.kyron.data.NationalCoverage
            .byRegionId(states, app.regions.activeRegionId())?.resultModel
            ?: Regions.nationalModel(app.regions.activeInfo())
        // Workstream D / FIX5: the map's copy of the shared Explore query
        // must be apostrophe-insensitive like Browse search (CatalogDb) —
        // a "McDonalds" filter used to hide every "McDonald's" pin here
        // even though the pin itself was on the map.
        val text = com.kyronapp.kyron.data.db.CatalogDb.stripApostrophes(q.text.trim())
        fun field(s: String) = com.kyronapp.kyron.data.db.CatalogDb.stripApostrophes(s)
        return places.filter { p ->
            (q.county == null || p.county == q.county) &&
                NationalCoverage.bandMatches(model, q.band, p.score) &&
                (text.isEmpty() || field(p.name).contains(text, true) || field(p.city).contains(text, true) ||
                    field(p.address).contains(text, true) || p.zip.contains(text) || field(p.county).contains(text, true))
        }
    }

    private fun render(places: List<Place>) {
        val mv = mapView ?: return
        mv.overlays.removeAll(mv.overlays.filterIsInstance<Marker>())
        selectedMarker = null

        val spacingPx = maxOf(
            MIN_PIN_SPACING_PX,
            56f * resources.displayMetrics.density
        )
        val projected = places.mapNotNull { place ->
            val lat = place.lat ?: return@mapNotNull null
            val lng = place.lng ?: return@mapNotNull null
            val pixel = android.graphics.Point()
            mv.projection.toPixels(GeoPoint(lat, lng), pixel)
            MapMarkerClusterer.Point(
                pixel.x.toFloat(), pixel.y.toFloat(), place.id, place
            )
        }
        val groups = MapMarkerClusterer.cluster(projected, spacingPx)
        var clusterCount = 0
        for (group in groups.take(MAX_OVERLAYS)) {
            val members = group.members.map { it.value }
            if (members.size == 1) {
                mv.overlays.add(pinMarker(members.first()))
            } else {
                clusterCount++
                mv.overlays.add(clusterMarker(group))
            }
        }
        val overlaysClipped = groups.size > MAX_OVERLAYS

        // The saved alert-area marker stays separate from the device fix.
        val home = Marker(mv)
        home.id = "__home__"
        home.position = GeoPoint(app.prefs.homeLat, app.prefs.homeLng)
        home.title = "Your area center — ${app.prefs.homeLabel}"
        home.icon = homeDotIcon()
        home.setAnchor(Marker.ANCHOR_CENTER, Marker.ANCHOR_CENTER)
        mv.overlays.add(0, home)
        deviceLocation?.let { mv.overlays.add(deviceLocationMarker(mv, it)) }

        // Pop-in: pins/clusters stagger-fade in so fresh renders read
        // as alive rather than appearing all at once.
        animateMarkersIn(mv)

        // Re-highlight the selected place if its pin survived the re-render.
        selected?.let { sel ->
            mv.overlays.filterIsInstance<Marker>()
                .firstOrNull { it.id == sel.id }
                ?.let { m ->
                    m.relatedObject = sel
                    selectedMarker = m
                    m.icon = pillIcon(
                        "pin",
                        if (sel.hasNumericScore) sel.score.toString() else sel.badgeText,
                        pinFill(sel), big = false, selected = true
                    )
                }
        }
        mv.invalidate()

        val filtered = currentFilter.text.isNotBlank() || currentFilter.county != null ||
            currentFilter.band != "All scores"
        val region = app.regions.activeInfo()
        val mappedCount = regionCache?.mapped ?: 0
        val mappedEmptyViewport = places.isEmpty() && mappedCount > 0
        val newStatus = buildString {
            if (places.isEmpty()) {
                if (mappedCount > 0) {
                    append(MapEmptyStatePolicy.mappedEmptyStatus(mappedCount, region.displayName))
                } else {
                    append("No verified locations in ${region.displayName} — places stay listed in Browse")
                }
            } else {
                append("${places.size} verified places in view")
                if (clusterCount > 0) {
                    val unit = if (clusterCount == 1) "cluster" else "clusters"
                    append(" · $clusterCount $unit — zoom in")
                }
                if (overlaysClipped) append(" · showing first $MAX_OVERLAYS groups")
            }
            if (filtered && !mappedEmptyViewport) append(" · filtered")
        }
        viewportEmpty = places.isEmpty()
        statusView?.let { sv ->
            if (sv.text.toString() != newStatus) {
                sv.text = newStatus
                sv.animate().cancel()
                sv.translationY = -14f
                sv.alpha = 0.4f
                sv.animate().translationY(0f).alpha(1f)
                    .setDuration(220)
                    .setInterpolator(android.view.animation.DecelerateInterpolator())
                    .start()
            }
        }
    }

    // -------------------------------------------------------------- markers

    // Per-place model cache — pin/cluster/sheet all call modelFor, hitting
    // the bundled national registry once per process at most.
    private var cacheStates: List<com.kyronapp.kyron.data.NationalCoverage.Jurisdiction>? = null
    private fun statesForModels(): List<com.kyronapp.kyron.data.NationalCoverage.Jurisdiction> {
        cacheStates ?: run {
            cacheStates = com.kyronapp.kyron.data.NationalCoverage.cached()
                ?: runCatching {
                    com.kyronapp.kyron.data.NationalCoverage.load(requireContext())
                }.getOrDefault(emptyList())
        }
        return cacheStates ?: emptyList()
    }

    /** The result model THIS place publishes under, resolved at SOURCE
     *  level (a state may contain sources with different scales; an
     *  unresolved place degrades to UNKNOWN, never to Alabama's scale). */
    private fun modelFor(p: Place): String =
        com.kyronapp.kyron.data.NationalCoverage.modelForPlace(statesForModels(), p)

    /**
     * Pin/cluster fill color, score-direction aware: on a 0–100 scale
     * HIGH is good; on a penalty scale HIGH is BAD. Non-numeric or
     * unknown-model scores stay neutral gray.
     */
    /**
     * Pin/cluster color for a numeric score under [model] — kept in
     * lockstep with the sheet badge in showSheet (numericTone →
     * green/lime|amber/red) so a pin and its card never disagree.
     */
    private fun bandColor(score: Int, model: String): Int =
        when (com.kyronapp.kyron.data.NationalCoverage.numericTone(model, score)) {
            1 -> 0xFF2E9E4F.toInt()
            2 -> if (model == com.kyronapp.kyron.data.NationalCoverage.MODEL_SCORE_100_HIGH)
                0xFF7AB648.toInt() else 0xFFE8A13A.toInt()
            3 -> 0xFFD9534F.toInt()
            else -> toneColor(0)
        }

    /** Tone colors for native (non-numeric) results: good/warn/bad/neutral. */
    private fun toneColor(tone: Int): Int = when (tone) {
        1 -> 0xFF2E9E4F.toInt()
        2 -> 0xFFE8A13A.toInt()
        3 -> 0xFFD9534F.toInt()
        else -> 0xFF8A97A5.toInt()
    }

    /**
     * Filled score pill: band-colored rounded pill with white text and a
     * soft grounding shadow — the color IS the information, readable at
     * state zoom. Selected pins grow a white halo ring and a darker
     * outline so they pop off a dense cluster of identical pills.
     */
    private fun pillIcon(
        key: String, text: String, band: Int, big: Boolean, selected: Boolean
    ): BitmapDrawable {
        val cacheKey = "$key|$text|$band|$big|$selected"
        iconCache[cacheKey]?.let { return it }
        val w = if (big) 150 else 128
        val h = if (big) 84 else 72
        val bmp = Bitmap.createBitmap(w, h + 16, Bitmap.Config.ARGB_8888)
        val c = Canvas(bmp)
        val cx = w / 2f
        // Soft grounding shadow under the pill.
        val shadow = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = 0x33000000; style = Paint.Style.FILL
        }
        c.drawOval(cx - w * 0.30f, h - 8f, cx + w * 0.30f, h + 10f, shadow)
        val rect = android.graphics.RectF(6f, 4f, w - 6f, h - 2f)
        val radius = h / 2f - 4f
        // Subtle darker under-edge for depth (paint the pill offset down
        // in a darkened band, then the face on top).
        val dark = android.graphics.Color.rgb(
            (android.graphics.Color.red(band) * 0.72f).toInt(),
            (android.graphics.Color.green(band) * 0.72f).toInt(),
            (android.graphics.Color.blue(band) * 0.72f).toInt()
        )
        c.drawRoundRect(
            android.graphics.RectF(6f, 7f, w - 6f, h + 1f), radius, radius,
            Paint(Paint.ANTI_ALIAS_FLAG).apply { color = dark; style = Paint.Style.FILL }
        )
        c.drawRoundRect(rect, radius, radius,
            Paint(Paint.ANTI_ALIAS_FLAG).apply { color = band; style = Paint.Style.FILL })
        if (selected) {
            // White halo + thin band outline so the selection reads at
            // any zoom without changing the pin's silhouette.
            c.drawRoundRect(
                android.graphics.RectF(2f, 0f, w - 2f, h + 2f), radius + 3f, radius + 3f,
                Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    color = 0xFFFFFFFF.toInt(); style = Paint.Style.STROKE; strokeWidth = 7f
                }
            )
            c.drawRoundRect(
                android.graphics.RectF(6f, 4f, w - 6f, h - 2f), radius, radius,
                Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    color = dark; style = Paint.Style.STROKE; strokeWidth = 3f
                }
            )
        }
        val tp = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFFFFFFFF.toInt()
            textAlign = Paint.Align.CENTER
            typeface = context?.let {
                androidx.core.content.res.ResourcesCompat.getFont(
                    it, R.font.barlowcondensed_bold)
            } ?: Typeface.DEFAULT_BOLD
        }
        // Shrink-to-fit: numbers stay big, long word badges (native
        // results like "Out of Business") shrink until they fit.
        tp.textSize = if (big) 40f else 34f
        while (tp.textSize > 15f && tp.measureText(text) > w - 30f) {
            tp.textSize -= 2f
        }
        val ty = h / 2f - (tp.descent() + tp.ascent()) / 2f - 1f
        c.drawText(text, cx, ty, tp)
        val d = BitmapDrawable(resources, bmp)
        iconCache[cacheKey] = d
        return d
    }

    private fun pinFill(p: Place): Int =
        if (p.hasNumericScore) bandColor(p.score, modelFor(p)) else toneColor(p.resultTone)

    /** Static marker for the saved alert-area center. */
    private fun homeDotIcon(): BitmapDrawable {
        iconCache["__home_dot__"]?.let { return it }
        val size = 56
        val bmp = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888)
        val c = Canvas(bmp)
        val cx = size / 2f
        c.drawCircle(cx, cx, 22f, Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = 0x331E6B38
        })
        c.drawCircle(cx, cx, 13f, Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFF1E6B38.toInt()
        })
        c.drawCircle(cx, cx, 10f, Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFFFFFFFF.toInt(); style = Paint.Style.STROKE; strokeWidth = 4f
        })
        val d = BitmapDrawable(resources, bmp)
        iconCache["__home_dot__"] = d
        return d
    }

    private fun deviceLocationMarker(mv: MapView, location: Location): Marker =
        Marker(mv).apply {
            id = "__device_location__"
            position = GeoPoint(location.latitude, location.longitude)
            title = "Device location"
            snippet = if (location.accuracy > 0f) {
                "Accuracy about ${location.accuracy.toInt()} m"
            } else {
                null
            }
            icon = deviceLocationIcon()
            setAnchor(Marker.ANCHOR_CENTER, Marker.ANCHOR_CENTER)
        }

    private fun deviceLocationIcon(): BitmapDrawable {
        iconCache["__device_location_icon__"]?.let { return it }
        val size = 56
        val bmp = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(bmp)
        val center = size / 2f
        canvas.drawCircle(center, center, 22f, Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = 0x332D7FF9
        })
        canvas.drawCircle(center, center, 13f, Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFF2D7FF9.toInt()
        })
        canvas.drawCircle(center, center, 10f, Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFFFFFFFF.toInt()
            style = Paint.Style.STROKE
            strokeWidth = 4f
        })
        return BitmapDrawable(resources, bmp).also {
            iconCache["__device_location_icon__"] = it
        }
    }

    private var selectedMarker: Marker? = null

    /** Cluster badge: filled dark pill-free circle, white count, ring in
     *  the worst member's band color — "how many" and "how bad" at once. */
    private fun clusterIcon(count: Int, band: Int): BitmapDrawable {
        val key = "clu|$count|$band"
        iconCache[key]?.let { return it }
        val size = if (count >= 100) 104 else 92
        val bmp = Bitmap.createBitmap(size, size, Bitmap.Config.ARGB_8888)
        val c = Canvas(bmp)
        val cx = size / 2f
        // Grounding shadow.
        c.drawOval(cx - size * 0.34f, size - 14f, cx + size * 0.34f, size + 2f,
            Paint(Paint.ANTI_ALIAS_FLAG).apply {
                color = 0x33000000; style = Paint.Style.FILL
            })
        // Band-colored outer ring.
        c.drawCircle(cx, cx - 4f, size / 2f - 6f,
            Paint(Paint.ANTI_ALIAS_FLAG).apply {
                color = band; style = Paint.Style.FILL
            })
        // White gap ring.
        c.drawCircle(cx, cx - 4f, size / 2f - 12f,
            Paint(Paint.ANTI_ALIAS_FLAG).apply {
                color = 0xFFFFFFFF.toInt(); style = Paint.Style.FILL
            })
        // Ink center.
        c.drawCircle(cx, cx - 4f, size / 2f - 18f,
            Paint(Paint.ANTI_ALIAS_FLAG).apply {
                color = 0xFF16352A.toInt(); style = Paint.Style.FILL
            })
        val tp = Paint(Paint.ANTI_ALIAS_FLAG).apply {
            color = 0xFFFFFFFF.toInt()
            textAlign = Paint.Align.CENTER
            typeface = Typeface.DEFAULT_BOLD
            textSize = if (count >= 100) 30f else 34f
        }
        val ty = cx - 4f - (tp.descent() + tp.ascent()) / 2f
        c.drawText(count.toString(), cx, ty, tp)
        val d = BitmapDrawable(resources, bmp)
        iconCache[key] = d
        return d
    }

    private fun pinMarker(p: Place): Marker {
        val mv = mapView!!
        val marker = Marker(mv)
        marker.id = p.id
        marker.position = GeoPoint(p.lat!!, p.lng!!)
        marker.icon = pillIcon(
            "pin", if (p.hasNumericScore) p.score.toString() else p.badgeText,
            pinFill(p), big = false, selected = false
        )
        // Anchor the geo-point to the pill's center (the bitmap extends
        // below the pill for its shadow strip).
        marker.setAnchor(Marker.ANCHOR_CENTER, 0.44f)
        marker.title = p.name
        marker.setOnMarkerClickListener { m, _ ->
            selectPin(m, p)
            true
        }
        return marker
    }

    /** Highlight the tapped pin (filled pill, raised above others) and
     *  open the place card. The previous selection reverts. */
    private fun selectPin(m: Marker, p: Place) {
        clearSelectedMarker()
        m.relatedObject = p
        selectedMarker = m
        m.icon = pillIcon(
            "pin", if (p.hasNumericScore) p.score.toString() else p.badgeText,
            pinFill(p), big = false, selected = true
        )
        mapView?.invalidate()
        showSheet(p)
        // If the pin now sits behind the sheet, nudge the camera so it
        // lands in the middle of the still-visible strip.
        val s = sheet ?: return
        s.post {
            val mv = mapView ?: return@post
            val pinPx = android.graphics.Point()
            mv.projection.toPixels(m.position, pinPx)
            val visibleH = mv.height - s.height
            val targetY = visibleH * 0.45f
            if (pinPx.y > targetY) {
                val newCenter = mv.projection.fromPixels(
                    mv.width / 2, (mv.height / 2f + (pinPx.y - targetY)).toInt()
                ) as GeoPoint
                mv.controller.animateTo(newCenter)
            }
        }
    }

    private fun clearSelectedMarker() {
        selectedMarker?.let { marker ->
            (marker.relatedObject as? Place)?.let { place ->
                marker.icon = pillIcon(
                    "pin",
                    if (place.hasNumericScore) place.score.toString() else place.badgeText,
                    pinFill(place), big = false, selected = false
                )
            }
        }
        selectedMarker = null
        mapView?.invalidate()
    }

    private fun clusterMarker(group: MapMarkerClusterer.Group<Place>): Marker {
        val mv = mapView!!
        val members = group.members.map { it.value }
        val representative = group.representative.value
        val scored = members.filter { it.hasNumericScore }
        // "Worst" is model-relative: on a 0–100 scale the LOWEST score is
        // worst; on a penalty scale the HIGHEST penalty is worst. Members
        // may even mix sources with different scales — each is judged by
        // its own registry model's tone, and the worst tone wins.
        val worstMember = scored.maxByOrNull {
            com.kyronapp.kyron.data.NationalCoverage.numericTone(modelFor(it), it.score)
        }
        val worst = worstMember?.score ?: Place.NO_SCORE
        val worstModel = worstMember?.let { modelFor(it) } ?: ""
        val penaltyScale = worstModel == com.kyronapp.kyron.data.NationalCoverage.MODEL_PENALTY_LOW
        // Ring color: worst numeric band when any member is scored;
        // otherwise the worst native-result tone (so a letter-grade
        // cluster containing a "C" reads red, not neutral gray).
        val ringColor = if (worst != Place.NO_SCORE) {
            bandColor(worst, worstModel)
        } else {
            toneColor(members.maxOfOrNull { it.resultTone } ?: 0)
        }
        val marker = Marker(mv)
        marker.id = "__cluster__"
        marker.position = GeoPoint(representative.lat!!, representative.lng!!)
        marker.icon = clusterIcon(members.size, ringColor)
        marker.setAnchor(Marker.ANCHOR_CENTER, Marker.ANCHOR_CENTER)
        marker.title = if (worst != Place.NO_SCORE) {
            if (penaltyScale) "${members.size} places — highest penalty $worst"
            else "${members.size} places — lowest score $worst"
        } else {
            "${members.size} places"
        }
        marker.setOnMarkerClickListener { _, _ ->
            if (MapMarkerClusterer.shouldShowMemberPicker(group.members, mv.canZoomIn())) {
                showClusterMemberPicker(members)
            } else {
                // Zoom is the primary drill-down. At co-located pixels or max
                // zoom, the member picker keeps every place individually selectable.
                mv.controller.animateTo(GeoPoint(representative.lat!!, representative.lng!!))
                mv.controller.setZoom(mv.zoomLevelDouble + 2.0)
            }
            true
        }
        return marker
    }

    private fun showClusterMemberPicker(members: List<Place>) {
        val places = members.sortedWith(
            compareBy<Place> { it.name }.thenBy { it.city }.thenBy { it.id }
        )
        val labels = places.map { place ->
            buildList {
                add(place.name)
                val address = listOf(place.address, place.city)
                    .filter(String::isNotBlank)
                    .joinToString(", ")
                if (address.isNotBlank()) add(address)
                if (place.badgeText.isNotBlank()) add(place.badgeText)
            }.joinToString(" · ")
        }.toTypedArray()

        AlertDialog.Builder(requireContext())
            .setTitle("Choose a place at this location")
            .setItems(labels) { _, index ->
                val place = places.getOrNull(index) ?: return@setItems
                clearSelectedMarker()
                val point = place.lat?.let { lat ->
                    place.lng?.let { lng -> GeoPoint(lat, lng) }
                }
                if (point != null) mapView?.controller?.animateTo(point)
                showSheet(place)
            }
            .setNegativeButton("Close", null)
            .show()
    }

    // ---------------------------------------------------------------- sheet

    private fun showSheet(p: Place) {
        val wasHidden = sheet?.visibility != View.VISIBLE
        selected = p
        val s = sheet ?: return
        s.visibility = View.VISIBLE
        if (wasHidden) {
            // Spring up from below with a soft overshoot — the card should
            // feel like it pops onto the map, not slides like a drawer.
            s.translationY = 90f
            s.alpha = 0f
            s.animate().translationY(0f).alpha(1f)
                .setDuration(340).setInterpolator(
                    android.view.animation.OvershootInterpolator(0.9f)
                ).start()
        }
        val root = view ?: return
        val badge = root.findViewById<TextView>(R.id.sheet_badge)
        badge.text = p.badgeText
        // Word badges (native results) need smaller type than numbers.
        badge.textSize = if (p.hasNumericScore) 24f else 11f
        // Placard badge: white tile + score-colored band + condensed
        // numeral — same tone as the pin (model-aware).
        val fill = pinFill(p)
        badge.setTextColor(fill)
        root.findViewById<View>(R.id.sheet_band).setBackgroundColor(fill)
        val sourceName = SourceRegistry.byId(p.source)?.displayName
            ?: Regions.sourceDisplayName(p.source)
        root.findViewById<TextView>(R.id.sheet_name).text = p.name
        root.findViewById<TextView>(R.id.sheet_meta).text = buildString {
            append(p.bandLabel)
            if (p.date.isNotBlank()) append(" · inspected ${Ui.fmtDate(p.date)}")
            if (p.inspections.size > 1) append(" · ${p.inspections.size} inspections")
            append("\n${sourceName}")
        }
        root.findViewById<TextView>(R.id.sheet_address).text = p.fullAddress()
        val why = p.inspections.firstOrNull()
            ?.takeIf { it.violations.isNotEmpty() && p.hasNumericScore }
            ?.let { WhySummary.summarize(it) }
        root.findViewById<TextView>(R.id.sheet_why).text = when {
            why != null -> "Why this score: $why"
            !p.hasNumericScore && p.nativeResult.isNotBlank() ->
                "Latest result: ${p.nativeResult}${if (p.date.isNotBlank()) " (${p.date})" else ""} — this jurisdiction publishes outcomes, not scores."
            !p.hasNumericScore -> "No inspection on file yet for this place."
            p.source == "JCDH" -> "Tap Full details to load the inspection findings for this place."
            else -> "Score and date only — $sourceName publishes scores without violation detail."
        }
        bindSheetFav(p)
    }

    private fun bindSheetFav(p: Place) {
        val fav = view?.findViewById<Button>(R.id.sheet_fav) ?: return
        val watching = app.prefs.favorites.contains(p.id)
        fav.text = if (watching) "Watching" else "Watch"
        // Classic compound-drawable star (the MaterialButton icon slot's
        // replacement): filled star while watching, outline otherwise.
        val icon = ContextCompat.getDrawable(
            fav.context, if (watching) R.drawable.ic_star else R.drawable.ic_star_border
        )?.mutate()
        icon?.setTint(ContextCompat.getColor(fav.context, R.color.kyron_primary))
        fav.setCompoundDrawablesWithIntrinsicBounds(icon, null, null, null)
    }

    private fun hideSheet() {
        clearSelectedMarker()
        selected = null
        mapView?.invalidate()
        val s = sheet ?: return
        if (s.visibility == View.VISIBLE) {
            s.animate().translationY(80f).alpha(0f).setDuration(180)
                .setInterpolator(android.view.animation.AccelerateInterpolator())
                .withEndAction {
                    s.visibility = View.GONE
                    s.translationY = 0f
                    s.alpha = 1f
                }.start()
        } else {
            s.visibility = View.GONE
        }
    }

    /** Stagger-fade pin/cluster markers in after a render — the
     *  "alive" entrance the map was missing. Cap at ~40 items so a
     *  dense city re-render doesn't queue hundreds of animators. */
    private fun animateMarkersIn(mv: MapView) {
        val pins = mv.overlays.filterIsInstance<Marker>()
            .filter { it.id != "__home__" && it.id != "__device_location__" }
        if (pins.size > 80) return  // too dense — instant is kinder
        pins.forEachIndexed { i, m ->
            m.alpha = 0f
            m.infoWindow = null
        }
        pins.take(40).forEachIndexed { i, m ->
            m.alpha = 0f
            val startAt = i * 14L
            android.animation.ValueAnimator.ofFloat(0f, 1f).apply {
                startDelay = startAt
                duration = 240
                addUpdateListener {
                    m.alpha = it.animatedValue as Float
                    mv.postInvalidate()
                }
                start()
            }
        }
        pins.drop(40).forEach { it.alpha = 1f }
    }

    /** Esri's tile service orders paths z/y/x; osmdroid's XYTileSource
     *  emits z/x/y. This subclass just reorders the two indices. */
    private class YXTileSource(
        name: String, zoomMin: Int, zoomMax: Int, tileSize: Int,
        ext: String, urls: Array<String>, copyright: String
    ) : org.osmdroid.tileprovider.tilesource.XYTileSource(
        name, zoomMin, zoomMax, tileSize, ext, urls, copyright
    ) {
        override fun getTileURLString(pMapTileIndex: Long): String =
            baseUrl +
                org.osmdroid.util.MapTileIndex.getZoom(pMapTileIndex) + "/" +
                org.osmdroid.util.MapTileIndex.getY(pMapTileIndex) + "/" +
                org.osmdroid.util.MapTileIndex.getX(pMapTileIndex) +
                mImageFilenameEnding
    }

    override fun onResume() {
        super.onResume()
        mapView?.onResume()
        refreshViewport() // area center / filters may have changed while hidden
    }

    override fun onPause() {
        mapView?.onPause()
        super.onPause()
    }

    override fun onDestroyView() {
        scope.cancel()
        mapView?.onDetach()
        mapView = null
        super.onDestroyView()
    }
}
