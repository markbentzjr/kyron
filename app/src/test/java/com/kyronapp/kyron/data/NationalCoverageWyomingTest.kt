package com.kyronapp.kyron.data

import android.app.Application
import com.kyronapp.kyron.ui.formatOfficialSources
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(application = Application::class, sdk = [34])
class NationalCoverageWyomingTest {

    @Test
    fun wyomingSourceScopeRestrictionsAndStagedPackAreExplicit() {
        val wyoming = NationalCoverage.load(RuntimeEnvironment.getApplication())
            .first { it.state == "WY" }
        val source = wyoming.sources.single { it.id == "wy-wda" }

        assertEquals(
            "WDA-administered areas; excludes local health departments in " +
                "Laramie, Natrona, Sublette, Sweetwater and Teton Counties, and " +
                "the City of Laramie",
            source.coverage
        )
        assertEquals(
            "Routine inspections only; follow-up and other inspection types " +
                "are not included. No redistribution terms verified; " +
                "address-level geocodes are unresolved.",
            source.restrictions
        )
        assertTrue(source.restrictions.contains("follow-up and other inspection types are not included"))
        assertEquals("built", wyoming.packStatus)
        assertEquals(NationalCoverage.AVAIL_STAGED_LOCAL, wyoming.packAvailability)
        assertNull(wyoming.packManifestUrl)
        assertEquals("", wyoming.artifactVerified)
        assertEquals("not-published", wyoming.packHostStatus)
        assertTrue(source.notes.contains("not downloadable"))

        val details = formatOfficialSources(wyoming)
        assertTrue(details.contains("Coverage: ${source.coverage}"))
        assertTrue(details.contains("Restrictions: ${source.restrictions}"))
    }
}
