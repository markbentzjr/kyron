package com.kyronapp.kyron.ui

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class MapLocationPolicyTest {

    @Test
    fun locationIsUsableOnlyForFiniteInRangeCoordinates() {
        assertTrue(MapLocationPolicy.isUsable(33.5186, -86.8104))
        assertFalse(MapLocationPolicy.isUsable(Double.NaN, -86.8104))
        assertFalse(MapLocationPolicy.isUsable(90.1, -86.8104))
        assertFalse(MapLocationPolicy.isUsable(33.5186, 180.1))
    }
}
