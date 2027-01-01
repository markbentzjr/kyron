package com.kyronapp.kyron.ui

import com.kyronapp.kyron.data.Inspection
import com.kyronapp.kyron.data.NationalCoverage
import com.kyronapp.kyron.data.Place
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.io.File

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class PlaceReportComposerTest {

    @Test
    fun composeUsesSelectedInspectionAndNamedRegistryAgency() {
        val registry = listOf(
            jurisdiction(
                sources = listOf(
                    source(
                        id = "al-mchd",
                        agency = "Mobile County Health Department",
                        website = "https://mchd.org/"
                    )
                )
            )
        )
        val place = place(
            id = "mchd_123",
            source = "MCHD",
            date = "9/1/2026",
            inspections = listOf(
                Inspection(score = 91, date = "9/1/2026"),
                Inspection(score = 84, date = "6/1/2026")
            )
        )
        val attribution = PlaceReportComposer.attributionFor(place, registry)

        val report = PlaceReportComposer.compose(place, place.inspections[1], attribution)

        assertEquals("Mobile County Health Department", attribution.agencyName)
        assertTrue(report.body.contains("Place identifier: mchd_123"))
        assertTrue(report.body.contains("Source agency: Mobile County Health Department"))
        assertTrue(report.body.contains("Source ID: MCHD"))
        assertTrue(report.body.contains("Inspection date shown: 6/1/2026"))
        assertFalse(report.body.contains("Inspection date shown: 9/1/2026"))
        assertTrue(report.body.contains("Result shown: Score 84"))
        assertTrue(report.body.contains("Agency website: https://mchd.org/"))
        assertTrue(report.body.contains("Kyron did not send it automatically"))
    }

    @Test
    fun composeLeavesAnEditableProblemPromptAndOmitsMissingOptionalLinks() {
        val place = place(id = "adph_abc", source = "ADPH", detailUrl = null)
        val attribution = PlaceReportSource("Alabama Department of Public Health")

        val report = PlaceReportComposer.compose(place, null, attribution)

        assertEquals("Possible inspection listing correction: Test Restaurant", report.subject)
        assertTrue(report.body.contains("Inspection date shown: 9/1/2026"))
        assertTrue(report.body.contains("What is wrong with this listing?"))
        assertFalse(report.body.contains("Official inspection record:"))
        assertFalse(report.body.contains("Agency website:"))
    }

    @Test
    fun composePreservesNativeResultsWithoutInventingAScore() {
        val inspection = Inspection(
            score = Place.NO_SCORE,
            date = "10/4/2026",
            nativeResult = "Warning Issued"
        )
        val place = place(
            date = "10/4/2026",
            inspections = listOf(inspection)
        ).copy(score = Place.NO_SCORE, nativeResult = "Warning Issued")

        val report = PlaceReportComposer.compose(
            place,
            inspection,
            PlaceReportSource("Florida Department of Business & Professional Regulation")
        )

        assertTrue(report.body.contains("Inspection date shown: 10/4/2026"))
        assertTrue(report.body.contains("Result shown: Warning Issued"))
        assertFalse(report.body.contains("Score -1"))
    }

    @Test
    fun attributionMatchesScPackSourceIdWithoutSingleSourceFallback() {
        val registry = listOf(
            jurisdiction(
                regionId = "us-sc",
                state = "SC",
                sources = listOf(
                    source(
                        id = "sc-scda",
                        agency = "South Carolina Department of Agriculture — Retail Food Safety",
                        website = "https://apps.dhec.sc.gov/Environment/FoodGrades/"
                    ),
                    source(
                        id = "sc-unrelated",
                        agency = "Unrelated second source",
                        website = "https://example.test/"
                    )
                )
            )
        )

        val attribution = PlaceReportComposer.attributionFor(
            place(id = "scda_123", source = "SCDA", state = "SC"),
            registry
        )

        assertEquals(
            "South Carolina Department of Agriculture — Retail Food Safety",
            attribution.agencyName
        )
        assertFalse(attribution.agencyName.contains("DHEC"))
    }

    @Test
    fun bundledRegistryAttributesScPackRowsToTheCurrentOwningAgency() {
        val registry = bundledRegistry()
        val southCarolina = registry.single { it.state == "SC" }
        val scda = southCarolina.sources.single { it.id == "sc-scda" }

        assertEquals(
            "South Carolina Department of Agriculture — Retail Food Safety",
            scda.agency
        )
        assertFalse(scda.agency.contains("DHEC"))

        val place = place(id = "scda_123", source = "SCDA", state = "SC")
        val attribution = PlaceReportComposer.attributionFor(place, registry)
        val report = PlaceReportComposer.compose(place, null, attribution)

        assertEquals(scda.agency, attribution.agencyName)
        assertEquals(scda.website, attribution.agencyWebsite)
        assertTrue(report.body.contains("Source agency: ${scda.agency}"))
        assertTrue(report.body.contains("Source ID: SCDA"))
        assertFalse(report.body.contains("South Carolina DHEC"))
    }

    @Test
    fun attributionFallsBackToCurrentScdaAgencyNameWhenRegistryIsUnavailable() {
        val reportSource = PlaceReportComposer.attributionFor(
            place(source = "SCDA", state = "SC"),
            emptyList()
        )

        assertEquals("South Carolina Dept. of Agriculture", reportSource.agencyName)
    }

    @Test
    fun attributionFallsBackToKnownPackAgencyNamesWhenRegistryIsUnavailable() {
        val reportSource = PlaceReportComposer.attributionFor(
            place(source = "GA-DPH", state = "GA"),
            emptyList()
        )

        assertEquals("Georgia Dept. of Public Health", reportSource.agencyName)
    }

    private fun place(
        id: String = "test_place",
        source: String = "ADPH",
        state: String = "AL",
        date: String = "9/1/2026",
        detailUrl: String? = "https://example.test/record",
        inspections: List<Inspection> = emptyList()
    ) = Place(
        id = id,
        name = "Test Restaurant",
        address = "100 Main St",
        city = "Birmingham",
        zip = "35203",
        county = "Jefferson",
        score = 91,
        date = date,
        source = source,
        detailUrl = detailUrl,
        inspections = inspections,
        state = state
    )

    private fun jurisdiction(
        sources: List<NationalCoverage.Source>,
        regionId: String = "us-al",
        state: String = "AL"
    ) = NationalCoverage.Jurisdiction(
        regionId = regionId,
        state = state,
        name = "Alabama",
        type = "state",
        resultModel = NationalCoverage.MODEL_SCORE_100_HIGH,
        sources = sources,
        packStatus = "bundled",
        packManifestUrl = null,
        packAvailability = NationalCoverage.AVAIL_DOWNLOADABLE,
        artifactVerified = "",
        packHostStatus = "",
        packHostChecked = "",
        centerLat = null,
        centerLng = null
    )


    private fun bundledRegistry(): List<NationalCoverage.Jurisdiction> {
        val file = listOf(
            File("src/main/assets/coverage/us_national_registry.json"),
            File("app/src/main/assets/coverage/us_national_registry.json")
        ).firstOrNull { it.isFile }
            ?: error("bundled coverage registry fixture not found")
        return NationalCoverage.parse(JSONObject(file.readText()))
    }

    private fun source(
        id: String,
        agency: String,
        website: String
    ) = NationalCoverage.Source(
        id = id,
        agency = agency,
        coverage = "Mobile County",
        access = "html",
        website = website,
        violations = "none",
        history = "some-history",
        resultModel = NationalCoverage.MODEL_SCORE_100_HIGH,
        status = NationalCoverage.STATUS_INTEGRATED,
        verified = "",
        blocker = "",
        restrictions = "",
        refresh = "",
        lastRefresh = "",
        notes = ""
    )
}
