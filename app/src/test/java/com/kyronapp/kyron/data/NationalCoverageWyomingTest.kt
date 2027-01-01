package com.kyronapp.kyron.data

import android.app.Application
import com.kyronapp.kyron.ui.formatOfficialSources
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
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
        assertTrue(source.nextStep.contains("reuse rights"))
        assertEquals("built", wyoming.packStatus)
        assertEquals(NationalCoverage.AVAIL_STAGED_LOCAL, wyoming.packAvailability)
        assertNull(wyoming.packManifestUrl)
        assertEquals("", wyoming.artifactVerified)
        assertEquals("not-published", wyoming.packHostStatus)
        assertTrue(source.notes.contains("not downloadable"))

        val details = formatOfficialSources(wyoming)
        assertTrue(details.contains("Coverage: ${source.coverage}"))
        assertTrue(details.contains("Restrictions: ${source.restrictions}"))
        assertTrue(details.contains("Next step: ${source.nextStep}"))
    }

    @Test
    fun unavailableSourcesExposeNextStepsAndUnknownNativeModels() {
        val rows = NationalCoverage.load(RuntimeEnvironment.getApplication())
        val unavailable = rows.flatMap { it.sources }
            .filter { it.status == "official-link-only" || it.status == "blocked" }
        assertTrue(unavailable.isNotEmpty())
        for (source in unavailable) {
            assertEquals(source.id, NationalCoverage.MODEL_UNKNOWN, source.resultModel)
            assertTrue("${source.id} needs an actionable next step", source.nextStep.isNotBlank())
        }

        val kentucky = rows.first { it.state == "KY" }
        val statewide = kentucky.sources.first { it.id == "ky-fragmented" }
        assertTrue(formatOfficialSources(kentucky).contains("Next step: ${statewide.nextStep}"))
    }

    @Test
    fun failedArtifactVerificationCannotBeRestoredByReachability() {
        val jurisdictions = NationalCoverage.parse(
            JSONObject(
                """{"jurisdictions":[
                    {"regionId":"us-ca","state":"CA","name":"California",
                     "pack_status":"published","pack_availability":"declared-only",
                     "pack_host_status":"verification-failed"},
                    {"regionId":"us-ny","state":"NY","name":"New York",
                     "pack_status":"published","pack_availability":"declared-only"},
                    {"regionId":"us-wa","state":"WA","name":"Washington",
                     "pack_status":"published","pack_availability":"downloadable-verified",
                     "pack_host_status":"verification-failed"}
                ]}"""
            )
        )

        assertFalse(NationalCoverage.canDownload(jurisdictions[0]))
        assertFalse(NationalCoverage.canDownload(jurisdictions[1]))
        assertFalse(NationalCoverage.canDownload(jurisdictions[2]))
    }
}
