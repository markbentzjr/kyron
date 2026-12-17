package com.kyronapp.kyron

import android.Manifest
import android.location.LocationManager

internal object LocationPermissionPolicy {

    fun requestPermissions(): Array<String> = arrayOf(
        Manifest.permission.ACCESS_FINE_LOCATION,
        Manifest.permission.ACCESS_COARSE_LOCATION
    )

    fun canUseLocation(fineGranted: Boolean, coarseGranted: Boolean): Boolean =
        fineGranted || coarseGranted

    fun providers(fineGranted: Boolean): List<String> =
        if (fineGranted) {
            listOf(LocationManager.GPS_PROVIDER, LocationManager.NETWORK_PROVIDER)
        } else {
            listOf(LocationManager.NETWORK_PROVIDER)
        }

    fun shouldOpenSettings(askedBefore: Boolean, shouldShowRationale: Boolean): Boolean =
        askedBefore && !shouldShowRationale
}
