package com.kyronapp.kyron.ui

import android.content.Intent
import android.content.pm.ActivityInfo
import android.content.pm.ResolveInfo
import org.robolectric.RuntimeEnvironment
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.Shadows.shadowOf
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class PlaceReportSharerTest {

    @Test
    fun sendIntentCarriesEditableSubjectAndBodyWithoutAPreselectedRecipient() {
        val report = report()

        val intent = PlaceReportSharer.sendIntent(report)

        assertEquals(Intent.ACTION_SEND, intent.action)
        assertEquals("text/plain", intent.type)
        assertEquals(report.subject, intent.getStringExtra(Intent.EXTRA_SUBJECT))
        assertEquals(report.body, intent.getStringExtra(Intent.EXTRA_TEXT))
        assertNull(intent.getStringArrayExtra(Intent.EXTRA_EMAIL))
    }

    @Test
    fun handlerLookupIsFalseWhenNoShareTargetIsInstalled() {
        val context = RuntimeEnvironment.getApplication()
        val intent = PlaceReportSharer.sendIntent(report())

        assertFalse(PlaceReportSharer.hasHandler(context.packageManager, intent))
    }

    @Test
    fun handlerLookupIsTrueWhenADefaultShareTargetIsInstalled() {
        val context = RuntimeEnvironment.getApplication()
        val intent = PlaceReportSharer.sendIntent(report())
        val target = ResolveInfo().apply {
            activityInfo = ActivityInfo().apply {
                packageName = "com.example.mail"
                name = "com.example.mail.ComposeActivity"
                exported = true
            }
        }
        shadowOf(context.packageManager).addResolveInfoForIntent(intent, target)

        assertTrue(PlaceReportSharer.hasHandler(context.packageManager, intent))
    }

    private fun report() = PlaceReport(
        subject = "Possible inspection listing correction: Test Restaurant",
        body = "Restaurant: Test Restaurant\nInspection date shown: 6/1/2026",
        agencyName = "Mobile County Health Department"
    )
}
