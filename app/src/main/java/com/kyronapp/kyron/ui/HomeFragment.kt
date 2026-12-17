package com.kyronapp.kyron.ui

import android.content.Intent
import android.content.res.ColorStateList
import android.os.Bundle
import android.view.Gravity
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.view.inputmethod.EditorInfo
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ProgressBar
import android.widget.TextView
import androidx.core.content.res.ResourcesCompat
import androidx.fragment.app.Fragment
import androidx.lifecycle.lifecycleScope
import com.kyronapp.kyron.KyronApplication
import com.kyronapp.kyron.MainActivity
import com.kyronapp.kyron.R
import com.kyronapp.kyron.data.ExploreState
import com.kyronapp.kyron.data.NearbyScoreInsights
import com.kyronapp.kyron.data.NationalCoverage
import com.kyronapp.kyron.data.Place
import com.kyronapp.kyron.data.Regions
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.collectLatest
import kotlinx.coroutines.launch
import java.util.Locale

/**
 * Landing tab: greeting and search, active-region stats, scale-safe nearby
 * insights, and shortcuts into the other tabs / Coverage.
 */
class HomeFragment : Fragment() {

    private lateinit var greeting: TextView
    private lateinit var regionSub: TextView
    private lateinit var search: EditText
    private lateinit var statPlaces: TextView
    private lateinit var statWatched: TextView
    private lateinit var statSync: TextView
    private lateinit var modelTitle: TextView
    private lateinit var modelBody: TextView
    private var catalogJob: Job? = null
    private var catalogLoaded = false
    private var catalogPlaces: List<Place> = emptyList()
    private var locationRefreshGeneration = 0
    private var nearbyCenter: NearbyCenter? = null

    private data class NearbyCenter(
        val latitude: Double,
        val longitude: Double,
        val isDevice: Boolean,
        val savedLabel: String
    )

    override fun onCreateView(
        inflater: LayoutInflater,
        container: ViewGroup?,
        savedInstanceState: Bundle?
    ): View = inflater.inflate(R.layout.fragment_home, container, false)

    override fun onViewCreated(v: View, savedInstanceState: Bundle?) {
        greeting = v.findViewById(R.id.home_greeting)
        regionSub = v.findViewById(R.id.home_region_sub)
        search = v.findViewById(R.id.home_search)
        statPlaces = v.findViewById(R.id.stat_places)
        statWatched = v.findViewById(R.id.stat_watched)
        statSync = v.findViewById(R.id.stat_sync)
        modelTitle = v.findViewById(R.id.home_model_title)
        modelBody = v.findViewById(R.id.home_model_body)

        search.setOnEditorActionListener { _, actionId, _ ->
            if (actionId == EditorInfo.IME_ACTION_SEARCH) {
                openBrowse(search.text.toString().trim())
                true
            } else false
        }

        val act = activity as? MainActivity
        v.findViewById<View>(R.id.action_browse).setOnClickListener { openBrowse("") }
        v.findViewById<View>(R.id.action_map).setOnClickListener { act?.selectTab(2) }
        // Notification rules + inbox live on their own screen — the
        // fourth tab is Account now.
        v.findViewById<View>(R.id.action_watch).setOnClickListener {
            startActivity(Intent(requireContext(), AlertsActivity::class.java))
        }
        v.findViewById<View>(R.id.action_regions).setOnClickListener {
            startActivity(Intent(requireContext(), CoverageActivity::class.java))
        }
        v.findViewById<View>(R.id.home_nearby_browse).setOnClickListener {
            openBrowse("")
        }

        // One orchestrated entrance per session — fragments stay alive,
        // so revisiting Home never replays it.
        if (!playedIntro) {
            playedIntro = true
            Ui.animateIn(greeting, 0)
            Ui.animateIn(regionSub, 50)
            Ui.animateIn(search, 90)
            Ui.animateIn(v.findViewById(R.id.home_stats), 170)
            Ui.animateIn(v.findViewById(R.id.home_nearby_card), 215)
            Ui.animateIn(v.findViewById(R.id.home_tiles), 265)
            Ui.animateIn(v.findViewById(R.id.home_model_card), 325)
        }
    }

    private var playedIntro = false

    // Per-place result model, resolved at source level — watched places
    // can come from a region other than the active one (a favorite
    // outlives a switch), so tone is never borrowed from the active
    // region's scale.
    private var cachedStates: List<NationalCoverage.Jurisdiction>? = null
    private fun statesForModels(): List<NationalCoverage.Jurisdiction> {
        cachedStates ?: run {
            cachedStates = NationalCoverage.cached()
                ?: runCatching { NationalCoverage.load(requireContext()) }
                    .getOrDefault(emptyList())
        }
        return cachedStates ?: emptyList()
    }
    private fun modelFor(p: com.kyronapp.kyron.data.Place): String =
        NationalCoverage.modelForPlace(statesForModels(), p)

    override fun onResume() {
        super.onResume()
        val app = (activity?.application as? KyronApplication) ?: return
        val host = activity as? MainActivity
        val info = app.regions.activeInfo()
        val locationGeneration = ++locationRefreshGeneration
        catalogLoaded = false
        nearbyCenter = null

        greeting.text = when (java.util.Calendar.getInstance()
            .get(java.util.Calendar.HOUR_OF_DAY)) {
            in 5..11 -> getString(R.string.home_greeting_morning)
            in 12..16 -> getString(R.string.home_greeting_afternoon)
            else -> getString(R.string.home_greeting_evening)
        }
        regionSub.text = getString(R.string.home_region_sub, info.displayName)

        val model = Regions.nationalModel(info)
        modelTitle.text = getString(R.string.home_model_title, info.displayName)
        modelBody.text = getString(
            when (model) {
                NationalCoverage.MODEL_SCORE_100_HIGH -> R.string.home_model_score
                NationalCoverage.MODEL_PENALTY_LOW -> R.string.home_model_penalty
                NationalCoverage.MODEL_LETTER_GRADE -> R.string.home_model_grade
                NationalCoverage.MODEL_PASS_FAIL -> R.string.home_model_passfail
                NationalCoverage.MODEL_DISPOSITION -> R.string.home_model_disposition
                NationalCoverage.MODEL_VIOLATIONS_ONLY -> R.string.home_model_violations
                else -> R.string.home_model_unknown
            }
        )
        bindModelKey(model)

        statWatched.text = "%,d".format(app.prefs.favorites.size)
        val syncMs = app.prefs.lastSyncMs
        statSync.text = if (syncMs <= 0L) getString(R.string.home_sync_never)
        else {
            val hrs = (System.currentTimeMillis() - syncMs) / 3_600_000L
            when {
                hrs < 1 -> getString(R.string.home_sync_lt1h)
                hrs < 48 -> getString(R.string.home_sync_hours, hrs)
                else -> getString(R.string.home_sync_days, hrs / 24)
            }
        }

        statPlaces.text = getString(R.string.home_stat_loading)
        catalogJob = viewLifecycleOwner.lifecycleScope.launch {
            app.repository.load()
            app.repository.places.collectLatest { places ->
                catalogPlaces = places
                catalogLoaded = true
                statPlaces.text = "%,d".format(places.count { it.regionId == info.regionId })
                val favorites = app.prefs.favorites
                val watched = places.filter { it.id in favorites }
                    .sortedWith(
                        compareByDescending<com.kyronapp.kyron.data.Place> { place ->
                            if (place.hasNumericScore) {
                                NationalCoverage.numericTone(modelFor(place), place.score)
                            } else {
                                place.resultTone
                            }
                        }.thenBy { place ->
                            if (!place.hasNumericScore) Int.MAX_VALUE
                            else if (modelFor(place) == NationalCoverage.MODEL_PENALTY_LOW) {
                                -place.score
                            } else {
                                place.score
                            }
                        }
                    )
                bindWatch(watched)
                bindNearbyInsights(app)
            }
        }

        updateNearbyCenter(app, host?.currentDeviceLocation)
        host?.refreshDeviceLocation { location ->
            if (locationGeneration == locationRefreshGeneration && isAdded) {
                updateNearbyCenter(app, location)
            }
        }
    }

    override fun onPause() {
        locationRefreshGeneration++
        catalogJob?.cancel()
        catalogJob = null
        super.onPause()
    }

    private fun bindWatch(places: List<Place>) {
        val block = view?.findViewById<View>(R.id.home_watch_block) ?: return
        val list = view?.findViewById<android.widget.LinearLayout>(R.id.home_watch_list) ?: return
        list.removeAllViews()
        if (places.isEmpty()) {
            block.visibility = View.GONE
            return
        }
        block.visibility = View.VISIBLE
        view?.findViewById<TextView>(R.id.home_watch_title)?.text =
            getString(R.string.home_watch_title, places.size)
        places.take(8).forEach { p ->
            list.addView(placeRow(p, modelFor(p)))
        }
    }

    private fun updateNearbyCenter(app: KyronApplication, location: android.location.Location?) {
        val deviceFix = location?.takeIf {
            it.latitude.isFinite() && it.longitude.isFinite() &&
                it.latitude in -90.0..90.0 && it.longitude in -180.0..180.0
        }
        nearbyCenter = if (deviceFix != null) {
            NearbyCenter(deviceFix.latitude, deviceFix.longitude, true, "")
        } else {
            NearbyCenter(app.prefs.homeLat, app.prefs.homeLng, false, app.prefs.homeLabel)
        }

        val radius = formatRadius(app.prefs.radiusMiles)
        view?.findViewById<TextView>(R.id.home_nearby_subtitle)?.text =
            if (nearbyCenter?.isDevice == true) {
                getString(R.string.home_nearby_device_center, radius)
            } else {
                getString(
                    R.string.home_nearby_saved_center,
                    radius,
                    nearbyCenter?.savedLabel.orEmpty()
                )
            }
        bindNearbyInsights(app)
    }

    private fun formatRadius(miles: Double): String {
        if (!miles.isFinite() || miles < 0.0) return "?"
        val formatted = String.format(Locale.getDefault(), "%.1f", miles)
        val decimal = java.text.DecimalFormatSymbols.getInstance().decimalSeparator
        return formatted.removeSuffix("${decimal}0")
    }

    private fun bindNearbyInsights(app: KyronApplication) {
        val models = view?.findViewById<LinearLayout>(R.id.home_nearby_models) ?: return
        val empty = view?.findViewById<TextView>(R.id.home_nearby_empty) ?: return
        val browse = view?.findViewById<TextView>(R.id.home_nearby_browse) ?: return
        models.removeAllViews()

        if (!catalogLoaded) {
            models.visibility = View.GONE
            empty.text = getString(R.string.home_nearby_loading)
            empty.visibility = View.VISIBLE
            browse.visibility = View.GONE
            return
        }

        val center = nearbyCenter ?: NearbyCenter(
            app.prefs.homeLat,
            app.prefs.homeLng,
            false,
            app.prefs.homeLabel
        )
        val summaries = NearbyScoreInsights.summarize(
            catalogPlaces.map { place ->
                NearbyScoreInsights.Result(place, modelFor(place))
            },
            center.latitude,
            center.longitude,
            app.prefs.radiusMiles
        )
        if (summaries.isEmpty()) {
            models.visibility = View.GONE
            empty.text = getString(R.string.home_nearby_empty)
            empty.visibility = View.VISIBLE
            browse.visibility = View.VISIBLE
            return
        }

        empty.visibility = View.GONE
        browse.visibility = View.GONE
        models.visibility = View.VISIBLE
        summaries.forEach { summary ->
            models.addView(nearbyModelCard(summary))
        }
    }

    private fun nearbyModelCard(summary: NearbyScoreInsights.Summary): View {
        val context = requireContext()
        val card = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundResource(R.drawable.card_green_bg)
            setPadding(dp(12f), dp(12f), dp(12f), dp(4f))
        }
        card.addView(TextView(context).apply {
            text = nearbyModelLabel(summary.model)
            setTextColor(androidx.core.content.ContextCompat.getColor(context, R.color.ink))
            textSize = 14f
            typeface = ResourcesCompat.getFont(context, R.font.barlow_semibold)
        })
        card.addView(TextView(context).apply {
            text = getString(R.string.home_nearby_result_count, summary.sampleCount)
            setTextColor(androidx.core.content.ContextCompat.getColor(context, R.color.muted))
            textSize = 11f
            setPadding(0, dp(2f), 0, dp(8f))
        })

        val average = summary.average
        val best = summary.best
        val worst = summary.worst
        if (NationalCoverage.isNumeric(summary.model) &&
            average != null && best != null && worst != null
        ) {
            card.addView(nearbyMetricsRow(summary, average, best, worst))
            card.addView(TextView(context).apply {
                text = getString(R.string.home_nearby_distribution)
                setTextColor(androidx.core.content.ContextCompat.getColor(context, R.color.muted))
                textSize = 11f
                setPadding(0, dp(12f), 0, dp(2f))
            })
            addDistributionRows(card, summary)
            if (best.id == worst.id) {
                addNearbyPlace(card, getString(R.string.home_nearby_best_worst), best, summary.model)
            } else {
                addNearbyPlace(card, getString(R.string.home_nearby_best), best, summary.model)
                addNearbyPlace(card, getString(R.string.home_nearby_worst), worst, summary.model)
            }
        } else {
            card.addView(TextView(context).apply {
                text = getString(R.string.home_nearby_outcomes)
                setTextColor(androidx.core.content.ContextCompat.getColor(context, R.color.muted))
                textSize = 11f
                setPadding(0, dp(4f), 0, dp(6f))
            })
            summary.outcomes.forEach { outcome ->
                card.addView(outcomeRow(outcome.label, outcome.count))
            }
        }
        return card.apply {
            layoutParams = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            ).apply { bottomMargin = dp(10f) }
        }
    }

    private fun nearbyModelLabel(model: String): String = getString(
        when (model) {
            NationalCoverage.MODEL_SCORE_100_HIGH -> R.string.home_nearby_model_score
            NationalCoverage.MODEL_PENALTY_LOW -> R.string.home_nearby_model_penalty
            NationalCoverage.MODEL_LETTER_GRADE -> R.string.home_nearby_model_grade
            NationalCoverage.MODEL_PASS_FAIL -> R.string.home_nearby_model_passfail
            NationalCoverage.MODEL_DISPOSITION -> R.string.home_nearby_model_disposition
            NationalCoverage.MODEL_VIOLATIONS_ONLY -> R.string.home_nearby_model_violations
            else -> R.string.home_nearby_model_unknown
        }
    )

    private fun nearbyMetricsRow(
        summary: NearbyScoreInsights.Summary,
        average: Double,
        best: Place,
        worst: Place
    ): View {
        val context = requireContext()
        val metrics = listOf(
            Triple(
                getString(R.string.home_nearby_average),
                String.format(Locale.getDefault(), "%.1f", average),
                androidx.core.content.ContextCompat.getColor(context, R.color.ink)
            ),
            Triple(
                getString(R.string.home_nearby_best),
                best.score.toString(),
                Ui.scoreColor(context, best, summary.model)
            ),
            Triple(
                getString(R.string.home_nearby_worst),
                worst.score.toString(),
                Ui.scoreColor(context, worst, summary.model)
            )
        )
        return LinearLayout(context).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            metrics.forEachIndexed { index, metric ->
                if (index > 0) {
                    addView(View(context).apply {
                        setBackgroundColor(
                            androidx.core.content.ContextCompat.getColor(context, R.color.line)
                        )
                    }, LinearLayout.LayoutParams(dp(1f), dp(32f)))
                }
                addView(LinearLayout(context).apply {
                    orientation = LinearLayout.VERTICAL
                    gravity = Gravity.CENTER
                    addView(TextView(context).apply {
                        text = metric.first
                        setTextColor(
                            androidx.core.content.ContextCompat.getColor(context, R.color.muted)
                        )
                        textSize = 10f
                    })
                    addView(TextView(context).apply {
                        text = metric.second
                        setTextColor(metric.third)
                        textSize = 22f
                        typeface = ResourcesCompat.getFont(context, R.font.barlowcondensed_bold)
                    })
                }, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
            }
        }
    }

    private fun addDistributionRows(
        parent: LinearLayout,
        summary: NearbyScoreInsights.Summary
    ) {
        summary.buckets.forEachIndexed { index, bucket ->
            val row = LinearLayout(requireContext()).apply {
                orientation = LinearLayout.HORIZONTAL
                gravity = Gravity.CENTER_VERTICAL
            }
            row.addView(TextView(requireContext()).apply {
                text = bucket.label
                setTextColor(
                    androidx.core.content.ContextCompat.getColor(context, R.color.ink)
                )
                textSize = 11f
                maxLines = 1
            }, LinearLayout.LayoutParams(dp(66f), ViewGroup.LayoutParams.WRAP_CONTENT))
            row.addView(ProgressBar(
                requireContext(),
                null,
                android.R.attr.progressBarStyleHorizontal
            ).apply {
                max = summary.sampleCount.coerceAtLeast(1)
                progress = bucket.count
                isIndeterminate = false
                progressTintList = ColorStateList.valueOf(bucketColor(summary.model, index))
                progressBackgroundTintList = ColorStateList.valueOf(
                    androidx.core.content.ContextCompat.getColor(context, R.color.line)
                )
            }, LinearLayout.LayoutParams(0, dp(7f), 1f))
            row.addView(TextView(requireContext()).apply {
                text = bucket.count.toString()
                gravity = Gravity.END
                setTextColor(
                    androidx.core.content.ContextCompat.getColor(context, R.color.muted)
                )
                textSize = 11f
            }, LinearLayout.LayoutParams(dp(28f), ViewGroup.LayoutParams.WRAP_CONTENT))
            parent.addView(row, LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = dp(5f) })
        }
    }

    private fun bucketColor(model: String, index: Int): Int {
        val colors = when (model) {
            NationalCoverage.MODEL_SCORE_100_HIGH ->
                listOf(0xFFD9534F.toInt(), 0xFF7AB648.toInt(), 0xFF2E9E4F.toInt())
            else ->
                listOf(0xFF2E9E4F.toInt(), 0xFFE8A13A.toInt(), 0xFFD9534F.toInt())
        }
        return colors.getOrElse(index) { colors.last() }
    }

    private fun addNearbyPlace(
        parent: LinearLayout,
        label: String,
        place: Place,
        model: String
    ) {
        val context = requireContext()
        val content = NearbyPlaceRowContent.from(label, place)
        val row = LinearLayout(context).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setBackgroundResource(R.drawable.card_bg)
            setPadding(dp(10f), dp(7f), dp(10f), dp(7f))
            isClickable = true
            isFocusable = true
            contentDescription = listOf(
                content.rank,
                content.placeName,
                content.badge,
                content.metadata
            ).joinToString(", ")
            stateListAnimator = android.animation.AnimatorInflater
                .loadStateListAnimator(context, R.animator.press_scale)
            setOnClickListener {
                (activity as? MainActivity)?.openPlace(place.id)
            }
        }
        row.addView(TextView(context).apply {
            text = content.rank.uppercase(Locale.getDefault())
            setTextColor(
                androidx.core.content.ContextCompat.getColor(context, R.color.muted)
            )
            textSize = 9f
            typeface = ResourcesCompat.getFont(context, R.font.barlow_semibold)
            maxLines = 1
            ellipsize = android.text.TextUtils.TruncateAt.END
        }, LinearLayout.LayoutParams(dp(68f), ViewGroup.LayoutParams.WRAP_CONTENT))

        val details = LinearLayout(context).apply {
            orientation = LinearLayout.VERTICAL
        }
        details.addView(TextView(context).apply {
            text = content.placeName
            setTextColor(
                androidx.core.content.ContextCompat.getColor(context, R.color.ink)
            )
            textSize = 13f
            typeface = ResourcesCompat.getFont(context, R.font.barlow_semibold)
            maxLines = 1
            ellipsize = android.text.TextUtils.TruncateAt.END
        })
        details.addView(TextView(context).apply {
            text = content.metadata
            setTextColor(
                androidx.core.content.ContextCompat.getColor(context, R.color.muted)
            )
            textSize = 11f
            maxLines = 1
            ellipsize = android.text.TextUtils.TruncateAt.END
        })
        row.addView(
            details,
            LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f)
        )
        row.addView(TextView(context).apply {
            text = content.badge
            setTextColor(Ui.scoreColor(context, place, model))
            textSize = 18f
            typeface = ResourcesCompat.getFont(context, R.font.barlowcondensed_bold)
            gravity = Gravity.END or Gravity.CENTER_VERTICAL
            maxLines = 1
            setPadding(dp(8f), 0, 0, 0)
        })
        row.addView(TextView(context).apply {
            text = content.trailingAffordance
            setTextColor(
                androidx.core.content.ContextCompat.getColor(context, R.color.muted)
            )
            textSize = 18f
            gravity = Gravity.CENTER
        }, LinearLayout.LayoutParams(dp(20f), ViewGroup.LayoutParams.WRAP_CONTENT))
        parent.addView(row, LinearLayout.LayoutParams(
            ViewGroup.LayoutParams.MATCH_PARENT,
            ViewGroup.LayoutParams.WRAP_CONTENT
        ).apply { bottomMargin = dp(6f) })
    }

    private fun outcomeRow(label: String, count: Int): View =
        LinearLayout(requireContext()).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            addView(TextView(context).apply {
                text = label
                setTextColor(
                    androidx.core.content.ContextCompat.getColor(context, R.color.ink)
                )
                textSize = 12f
            }, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
            addView(TextView(context).apply {
                text = count.toString()
                setTextColor(
                    androidx.core.content.ContextCompat.getColor(context, R.color.ink)
                )
                textSize = 13f
                typeface = ResourcesCompat.getFont(context, R.font.barlowcondensed_bold)
            })
        }.apply {
            layoutParams = LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.WRAP_CONTENT
            ).apply { topMargin = dp(6f) }
        }

    private fun dp(value: Float): Int =
        (value * resources.displayMetrics.density).toInt()

    /** Placard row with the source-native result; tapping opens its detail. */
    private fun placeRow(
        p: com.kyronapp.kyron.data.Place,
        model: String
    ): View {
        val ctx = requireContext()
        val dp = resources.displayMetrics.density
        fun d(v: Float) = (v * dp).toInt()
        val scoreCol = Ui.scoreColor(ctx, p, model)

        val row = android.widget.LinearLayout(ctx).apply {
            orientation = android.widget.LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setBackgroundResource(R.drawable.card_bg)
            setPadding(d(10f), d(10f), d(14f), d(10f))
            isClickable = true; isFocusable = true
            stateListAnimator = android.animation.AnimatorInflater
                .loadStateListAnimator(context, R.animator.press_scale)
            setOnClickListener {
                (activity as? MainActivity)?.openPlace(p.id)
            }
        }

        // Placard: white tile + score-colored top band + big condensed numeral.
        val placard = FrameLayout(ctx).apply {
            setBackgroundResource(R.drawable.placard_tile)
            clipToOutline = true
        }
        placard.addView(
            View(ctx).apply { setBackgroundColor(scoreCol) },
            FrameLayout.LayoutParams(-1, d(4f), Gravity.TOP)
        )
        placard.addView(
            TextView(ctx).apply {
                text = p.badgeText
                setTextColor(scoreCol)
                textSize = if (p.hasNumericScore) 26f else 13f
                typeface = ResourcesCompat.getFont(ctx, R.font.barlowcondensed_bold)
                gravity = Gravity.CENTER
                maxLines = 1
                ellipsize = android.text.TextUtils.TruncateAt.END
            },
            FrameLayout.LayoutParams(-1, -1)
        )
        row.addView(placard, android.widget.LinearLayout.LayoutParams(d(56f), d(62f)))

        val texts = android.widget.LinearLayout(ctx).apply {
            orientation = android.widget.LinearLayout.VERTICAL
            setPadding(d(14f), 0, 0, 0)
        }
        texts.addView(TextView(ctx).apply {
            text = p.name
            setTextColor(androidx.core.content.ContextCompat.getColor(ctx, R.color.ink))
            textSize = 15f
            typeface = ResourcesCompat.getFont(ctx, R.font.barlow_semibold)
            maxLines = 1
            ellipsize = android.text.TextUtils.TruncateAt.END
        })
        texts.addView(TextView(ctx).apply {
            text = buildString {
                if (p.date.isNotBlank()) append(Ui.fmtDate(p.date))
                if (p.city.isNotBlank()) {
                    if (isNotEmpty()) append("  ·  ")
                    append(Ui.titleCase(p.city))
                }
            }.ifBlank { p.bandLabel }
            setTextColor(androidx.core.content.ContextCompat.getColor(ctx, R.color.muted))
            textSize = 12.5f
            setPadding(0, d(2f), 0, 0)
            maxLines = 1
            ellipsize = android.text.TextUtils.TruncateAt.END
        })
        row.addView(texts, android.widget.LinearLayout.LayoutParams(0, -2, 1f))
        row.layoutParams = android.widget.LinearLayout.LayoutParams(-1, -2).apply {
            bottomMargin = d(10f)
        }
        return row
    }

    /** Visual score key under the explainer — colored dots + labels so the
     *  scale is seen, not decoded. Hidden for models with no fixed key. */
    private fun bindModelKey(model: String) {
        val row = view?.findViewById<android.widget.LinearLayout>(R.id.home_model_key) ?: return
        row.removeAllViews()
        val green = 0xFF2E9E4F.toInt()
        val lime = 0xFF7AB648.toInt()
        val amber = 0xFFE8A13A.toInt()
        val red = 0xFFD9534F.toInt()
        val chips: List<Pair<String, Int>> = when (model) {
            NationalCoverage.MODEL_SCORE_100_HIGH ->
                listOf("95+ Excellent" to green, "85–94 Okay" to lime, "<85 Needs work" to red)
            NationalCoverage.MODEL_PENALTY_LOW ->
                listOf("0–13 Low" to green, "14–27 Watch" to amber, "28+ High" to red)
            NationalCoverage.MODEL_LETTER_GRADE ->
                listOf("A Pass" to green, "B Follow-up" to amber, "C Fail" to red)
            NationalCoverage.MODEL_PASS_FAIL ->
                listOf("Pass" to green, "Conditional" to amber, "Fail" to red)
            else -> emptyList()
        }
        if (chips.isEmpty()) {
            row.visibility = View.GONE
            return
        }
        row.visibility = View.VISIBLE
        val dp = resources.displayMetrics.density
        chips.forEach { (label, color) ->
            val chip = TextView(requireContext()).apply {
                text = label
                textSize = 12f
                setTextColor(androidx.core.content.ContextCompat.getColor(context, R.color.ink))
                setBackgroundResource(R.drawable.chip_off_bg)
                setTypeface(typeface, android.graphics.Typeface.BOLD)
                gravity = android.view.Gravity.CENTER_VERTICAL
                setPadding((10 * dp).toInt(), (6 * dp).toInt(), (10 * dp).toInt(), (6 * dp).toInt())
                val dot = androidx.core.content.ContextCompat.getDrawable(
                    context, R.drawable.ic_dot
                )?.mutate()
                dot?.setTint(color)
                setCompoundDrawablesWithIntrinsicBounds(dot, null, null, null)
                compoundDrawablePadding = (6 * dp).toInt()
            }
            row.addView(chip, android.widget.LinearLayout.LayoutParams(-2, -2).apply {
                marginEnd = (8 * dp).toInt()
            })
        }
    }

    /** Routes into Browse (tab index 1) with the query staged in
     *  [ExploreState.pendingSearch]; Browse applies it on show. */
    private fun openBrowse(q: String) {
        ExploreState.pendingSearch = q
        (activity as? MainActivity)?.selectTab(1)
    }
}
