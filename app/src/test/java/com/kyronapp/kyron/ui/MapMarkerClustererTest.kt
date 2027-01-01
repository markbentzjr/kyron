package com.kyronapp.kyron.ui

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.math.PI
import kotlin.math.ln
import kotlin.math.sin
import kotlin.math.sqrt

private data class GeoRef(val id: String, val lat: Double, val lng: Double)

private val birminghamScreenshotPlaces = listOf(
    GeoRef("jcdh_13566", 33.473731369447, -86.808498263658),
    GeoRef("jcdh_13702", 33.464299141823, -86.820401497118),
    GeoRef("jcdh_13724", 33.63717073368, -86.683893090733),
    GeoRef("jcdh_16186", 33.649447375528, -86.683370139793),
    GeoRef("jcdh_17979", 33.333919992654, -86.993959265003),
    GeoRef("jcdh_19638", 33.476675188124, -86.81213746861),
    GeoRef("jcdh_20249", 33.449942476683, -86.788672716083),
    GeoRef("jcdh_20752", 33.529276417662, -86.780657759411),
    GeoRef("jcdh_21000", 33.418755105294, -86.920593449047),
    GeoRef("jcdh_22410", 33.449942476683, -86.788672716083),
    GeoRef("jcdh_22872", 33.63717073368, -86.683893090733),
    GeoRef("jcdh_23160", 33.468439700879, -86.81903664918),
    GeoRef("jcdh_24683", 33.344183495271, -86.848646219622),
    GeoRef("jcdh_24825", 33.584041693377, -86.773156705456),
    GeoRef("jcdh_24989", 33.349119550861, -86.868505275229),
    GeoRef("jcdh_25029", 33.630907152153, -86.729320438394),
    GeoRef("jcdh_25085", 33.438965164937, -86.788961752499),
    GeoRef("jcdh_25349", 33.812204586162, -86.809516085382),
    GeoRef("jcdh_26552", 33.409368595747, -86.957011371488),
    GeoRef("jcdh_26645", 33.459767682494, -86.790825794164),
    GeoRef("jcdh_26982", 33.483126981572, -86.773507814127),
    GeoRef("jcdh_27160", 33.349305343635, -86.867861996835),
    GeoRef("jcdh_27681", 33.65173218715, -86.816597270679),
    GeoRef("jcdh_27710", 33.409368595747, -86.957011371488),
    GeoRef("jcdh_27792", 33.608461925284, -86.688848651525),
    GeoRef("jcdh_28327", 33.614067030095, -86.678534701239),
    GeoRef("jcdh_28397", 33.344183495271, -86.848646219622),
    GeoRef("jcdh_28412", 33.587975650101, -86.697409739913),
    GeoRef("jcdh_28493", 33.651913989236, -86.810241008042),
    GeoRef("jcdh_28634", 33.542800615854, -86.710732029838),
    GeoRef("jcdh_28688", 33.527302258273, -86.717809737954),
    GeoRef("jcdh_28711", 33.379444860266, -86.799745423182),
    GeoRef("jcdh_28907", 33.479532937666, -86.789441064534),
    GeoRef("jcdh_29116", 33.527302258273, -86.717809737954),
    GeoRef("jcdh_29427", 33.614067030095, -86.678534701239),
    GeoRef("jcdh_29537", 33.409368595747, -86.957011371488),
    GeoRef("jcdh_29665", 33.409368595747, -86.957011371488),
    GeoRef("jcdh_29858", 33.369467441652, -86.801797712937),
    GeoRef("jcdh_30010", 33.64770620544, -86.825195912798),
    GeoRef("jcdh_5467", 33.530464192609, -86.777242941142),
    GeoRef("jcdh_8701", 33.59368170127, -86.695282021598)
)

class MapMarkerClustererTest {
    private data class PlaceRef(val id: String)

    @Test
    fun nearbyPointsClusterWhileDistantPointsRemainIndependent() {
        val points = listOf(
            MapMarkerClusterer.Point(10f, 10f, "a", PlaceRef("a")),
            MapMarkerClusterer.Point(80f, 10f, "b", PlaceRef("b")),
            MapMarkerClusterer.Point(300f, 10f, "c", PlaceRef("c"))
        )

        val groups = MapMarkerClusterer.cluster(points, minSpacingPx = 100f)

        assertEquals(
            listOf(listOf("a", "b"), listOf("c")),
            groups.map { group -> group.members.map { it.id } }
        )
        assertEquals("a", groups.first().representative.id)
    }

    @Test
    fun groupingIsStableWhenInputOrderChanges() {
        val points = listOf(
            MapMarkerClusterer.Point(0f, 0f, "b", PlaceRef("b")),
            MapMarkerClusterer.Point(40f, 0f, "a", PlaceRef("a")),
            MapMarkerClusterer.Point(220f, 0f, "c", PlaceRef("c"))
        )

        val forward = MapMarkerClusterer.cluster(points, minSpacingPx = 100f)
        val reversed = MapMarkerClusterer.cluster(points.reversed(), minSpacingPx = 100f)

        assertEquals(
            forward.map { group -> group.members.map { it.id } },
            reversed.map { group -> group.members.map { it.id } }
        )
        assertEquals(
            forward.map { it.representative.id },
            reversed.map { it.representative.id }
        )
    }

    @Test
    fun unseparableClustersOfferMemberSelection() {
        val coincident = listOf(
            MapMarkerClusterer.Point(10f, 10f, "a", PlaceRef("a")),
            MapMarkerClusterer.Point(10f, 10f, "b", PlaceRef("b"))
        )
        val nearby = listOf(
            MapMarkerClusterer.Point(10f, 10f, "a", PlaceRef("a")),
            MapMarkerClusterer.Point(80f, 10f, "b", PlaceRef("b"))
        )

        assertTrue(
            MapMarkerClusterer.shouldShowMemberPicker(
                coincident,
                canZoomIn = true
            )
        )
        assertFalse(
            MapMarkerClusterer.shouldShowMemberPicker(
                nearby,
                canZoomIn = true
            )
        )
        assertTrue(
            MapMarkerClusterer.shouldShowMemberPicker(
                nearby,
                canZoomIn = false
            )
        )
        assertFalse(
            MapMarkerClusterer.shouldShowMemberPicker(
                nearby.take(1),
                canZoomIn = false
            )
        )
    }

    @Test
    fun birminghamScreenshotCaseRespondsToScreenSpaceZoom() {
        val wideGroups = MapMarkerClusterer.cluster(
            project(birminghamScreenshotPlaces, zoom = 10),
            minSpacingPx = 176f
        )
        val closeGroups = MapMarkerClusterer.cluster(
            project(birminghamScreenshotPlaces, zoom = 15),
            minSpacingPx = 176f
        )

        assertEquals(41, birminghamScreenshotPlaces.size)
        assertTrue(wideGroups.any { it.members.size > 1 })
        assertTrue(closeGroups.size > wideGroups.size)
        assertRepresentativesAreSpaced(wideGroups, minSpacingPx = 176f)
        assertRepresentativesAreSpaced(closeGroups, minSpacingPx = 176f)
    }

    @Test
    fun sparseScreenshotPlacesSeparateWhenZoomedIn() {
        val groups = MapMarkerClusterer.cluster(
            project(birminghamScreenshotPlaces, zoom = 15),
            minSpacingPx = 176f
        )
        val singletonIds = groups
            .filter { it.members.size == 1 }
            .map { it.representative.id }
            .toSet()

        assertTrue(singletonIds.containsAll(listOf("jcdh_25349", "jcdh_16186", "jcdh_17979")))
    }

    @Test
    fun coincidentScreenshotPlacesStayInOneClusterAtEveryZoom() {
        val coincidentSets = listOf(
            setOf("jcdh_13724", "jcdh_22872"),
            setOf("jcdh_20249", "jcdh_22410"),
            setOf("jcdh_26552", "jcdh_27710", "jcdh_29537", "jcdh_29665"),
            setOf("jcdh_28327", "jcdh_29427"),
            setOf("jcdh_28688", "jcdh_29116"),
            setOf("jcdh_24683", "jcdh_28397")
        )

        for (zoom in listOf(10, 12, 15, 19)) {
            val groups = MapMarkerClusterer.cluster(
                project(birminghamScreenshotPlaces, zoom),
                minSpacingPx = 176f
            )
            for (ids in coincidentSets) {
                val containingGroups = groups.filter { group ->
                    group.members.any { it.id in ids }
                }
                assertEquals("coincident members split at zoom $zoom: $ids", 1, containingGroups.size)
            }
        }
    }

    @Test
    fun coincidentScreenshotPlacesUseMemberPicker() {
        val points = project(
            birminghamScreenshotPlaces.filter { it.id == "jcdh_13724" || it.id == "jcdh_22872" },
            zoom = 19
        )

        assertEquals(2, points.size)
        assertTrue(MapMarkerClusterer.shouldShowMemberPicker(points, canZoomIn = true))
    }

    private fun project(places: List<GeoRef>, zoom: Int): List<MapMarkerClusterer.Point<GeoRef>> {
        val worldSize = 256.0 * (1 shl zoom)
        val projected = places.map { place ->
            val x = (place.lng + 180.0) / 360.0 * worldSize
            val latitude = Math.toRadians(place.lat)
            val mercator = ln((1.0 + sin(latitude)) / (1.0 - sin(latitude)))
            val y = (0.5 - mercator / (4.0 * PI)) * worldSize
            x to y
        }
        val originX = projected.minOf { it.first }
        val originY = projected.minOf { it.second }
        return places.zip(projected).map { (place, projectedPoint) ->
            MapMarkerClusterer.Point(
                (projectedPoint.first - originX).toFloat(),
                (projectedPoint.second - originY).toFloat(),
                place.id,
                place
            )
        }
    }

    private fun assertRepresentativesAreSpaced(
        groups: List<MapMarkerClusterer.Group<GeoRef>>,
        minSpacingPx: Float
    ) {
        for ((index, group) in groups.withIndex()) {
            for (other in groups.take(index)) {
                val dx = group.representative.x - other.representative.x
                val dy = group.representative.y - other.representative.y
                val distance = sqrt((dx * dx + dy * dy).toDouble())
                assertTrue(
                    "representatives ${other.representative.id} and ${group.representative.id} overlap at $distance px",
                    distance >= minSpacingPx - 0.001
                )
            }
        }
    }

}
