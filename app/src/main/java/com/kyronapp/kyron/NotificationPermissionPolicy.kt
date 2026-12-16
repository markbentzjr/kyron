package com.kyronapp.kyron

internal fun shouldRequestNotificationPermissionPrompt(
    sdkInt: Int,
    permissionGranted: Boolean,
    alreadyAsked: Boolean,
    welcomeVisible: Boolean
): Boolean =
    sdkInt >= 33 &&
        !permissionGranted &&
        !alreadyAsked &&
        !welcomeVisible
