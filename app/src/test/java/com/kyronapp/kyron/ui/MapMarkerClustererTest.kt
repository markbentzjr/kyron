package com.kyronapp.kyron.ui

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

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
}
