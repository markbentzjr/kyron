package com.kyronapp.kyron.ui

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class MapEmptyStatePolicyTest {

    @Test
    fun mappedPlacesNeverShowTheOutsideViewportFallback() {
        assertFalse(MapEmptyStatePolicy.shouldShowBrowseFallback(mappedCount = 1))
        assertFalse(MapEmptyStatePolicy.shouldShowBrowseFallback(mappedCount = 250))
    }

    @Test
    fun regionWithoutMappedPlacesKeepsTheBrowseFallback() {
        assertTrue(MapEmptyStatePolicy.shouldShowBrowseFallback(mappedCount = 0))
    }

    @Test
    fun mappedEmptyViewportStatusShowsOnlyCountAndRegion() {
        assertEquals(
            "41 places mapped in Alabama",
            MapEmptyStatePolicy.mappedEmptyStatus(41, "Alabama")
        )
    }
}
