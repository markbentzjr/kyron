package com.kyronapp.kyron

import android.Manifest
import android.location.LocationManager
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class LocationPermissionPolicyTest {

    @Test
    fun requestIncludesFineAndCoarseTogether() {
        assertEquals(
            setOf(
                Manifest.permission.ACCESS_FINE_LOCATION,
                Manifest.permission.ACCESS_COARSE_LOCATION
            ),
            LocationPermissionPolicy.requestPermissions().toSet()
        )
    }

    @Test
    fun coarseOnlyAndFineGrantsBothAllowLocationUse() {
        assertTrue(LocationPermissionPolicy.canUseLocation(false, true))
        assertTrue(LocationPermissionPolicy.canUseLocation(true, false))
        assertTrue(LocationPermissionPolicy.canUseLocation(true, true))
        assertFalse(LocationPermissionPolicy.canUseLocation(false, false))
    }

    @Test
    fun coarseOnlyUsesNetworkProviderAndFineMayUseGps() {
        assertEquals(
            listOf(LocationManager.NETWORK_PROVIDER),
            LocationPermissionPolicy.providers(fineGranted = false)
        )
        assertEquals(
            listOf(LocationManager.GPS_PROVIDER, LocationManager.NETWORK_PROVIDER),
            LocationPermissionPolicy.providers(fineGranted = true)
        )
    }

    @Test
    fun firstDenialWithoutRationaleDoesNotOfferSettings() {
        assertFalse(LocationPermissionPolicy.shouldOpenSettings(askedBefore = false, shouldShowRationale = false))
    }

    @Test
    fun priorDenialWithRationaleCanBeRetried() {
        assertFalse(LocationPermissionPolicy.shouldOpenSettings(askedBefore = true, shouldShowRationale = true))
    }

    @Test
    fun priorDenialWithoutRationaleOffersSettings() {
        assertTrue(LocationPermissionPolicy.shouldOpenSettings(askedBefore = true, shouldShowRationale = false))
    }
}
