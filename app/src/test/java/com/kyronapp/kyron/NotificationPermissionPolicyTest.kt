package com.kyronapp.kyron

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class NotificationPermissionPolicyTest {
    @Test
    fun firstRunWelcomePreventsPermissionDialogStacking() {
        assertFalse(
            shouldRequestNotificationPermissionPrompt(
                sdkInt = 36,
                permissionGranted = false,
                alreadyAsked = false,
                welcomeVisible = true
            )
        )
    }

    @Test
    fun permissionCanBeRequestedAfterWelcomeIsDismissed() {
        assertTrue(
            shouldRequestNotificationPermissionPrompt(
                sdkInt = 36,
                permissionGranted = false,
                alreadyAsked = false,
                welcomeVisible = false
            )
        )
    }

    @Test
    fun promptIsSkippedWhenUnavailableGrantedOrPreviouslyAsked() {
        assertFalse(
            shouldRequestNotificationPermissionPrompt(
                sdkInt = 32,
                permissionGranted = false,
                alreadyAsked = false,
                welcomeVisible = false
            )
        )
        assertFalse(
            shouldRequestNotificationPermissionPrompt(
                sdkInt = 36,
                permissionGranted = true,
                alreadyAsked = false,
                welcomeVisible = false
            )
        )
        assertFalse(
            shouldRequestNotificationPermissionPrompt(
                sdkInt = 36,
                permissionGranted = false,
                alreadyAsked = true,
                welcomeVisible = false
            )
        )
    }
}
