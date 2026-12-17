package com.kyronapp.kyron.data

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class NearbyScoreInsightsTest {

    @Test
    fun score100UsesRadiusAndProducesAverageBestWorstAndBands() {
        val results = listOf(
            result(place("best", 95, lat = 0.0), NationalCoverage.MODEL_SCORE_100_HIGH),
            result(place("worst", 85, lat = 0.1), NationalCoverage.MODEL_SCORE_100_HIGH),
            result(place("outside", 10, lat = 0.2), NationalCoverage.MODEL_SCORE_100_HIGH),
            result(place("unmapped", 50, lat = null, lng = null), NationalCoverage.MODEL_SCORE_100_HIGH),
            result(place("legacy", 60, accepted = false), NationalCoverage.MODEL_SCORE_100_HIGH)
        )

        val summary = NearbyScoreInsights.summarize(results, 0.0, 0.0, 10.0).single()

        assertEquals(2, summary.sampleCount)
        assertEquals(90.0, summary.average!!, 0.0)
        assertEquals("best", summary.best!!.id)
        assertEquals("worst", summary.worst!!.id)
        assertEquals(
            listOf(
                NearbyScoreInsights.Bucket("Below 85", 0),
                NearbyScoreInsights.Bucket("85–94", 1),
                NearbyScoreInsights.Bucket("95+", 1)
            ),
            summary.buckets
        )
    }

    @Test
    fun radiusBoundaryIncludesJustInsideAndExcludesJustOutside() {
        val results = listOf(
            result(place("inside", 95, lat = 0.1447), NationalCoverage.MODEL_SCORE_100_HIGH),
            result(place("outside", 85, lat = 0.1448), NationalCoverage.MODEL_SCORE_100_HIGH)
        )

        val summary = NearbyScoreInsights.summarize(results, 0.0, 0.0, 10.0).single()

        assertEquals(1, summary.sampleCount)
        assertEquals("inside", summary.best!!.id)
    }

    @Test
    fun penaltyScaleReversesBestWorst() {
        val results = listOf(
            result(place("fewest", 4), NationalCoverage.MODEL_PENALTY_LOW),
            result(place("most", 29), NationalCoverage.MODEL_PENALTY_LOW)
        )

        val summary = NearbyScoreInsights.summarize(results, 0.0, 0.0, 10.0).single()

        assertEquals(2, summary.sampleCount)
        assertEquals(16.5, summary.average!!, 0.0)
        assertEquals("fewest", summary.best!!.id)
        assertEquals("most", summary.worst!!.id)
        assertEquals(
            listOf(
                NearbyScoreInsights.Bucket("0–13", 1),
                NearbyScoreInsights.Bucket("14–27", 0),
                NearbyScoreInsights.Bucket("28+", 1)
            ),
            summary.buckets
        )
    }

    @Test
    fun differentModelsAreNotPooled() {
        val results = listOf(
            result(place("score", 95), NationalCoverage.MODEL_SCORE_100_HIGH),
            result(place("penalty", 4), NationalCoverage.MODEL_PENALTY_LOW)
        )

        val summaries = NearbyScoreInsights.summarize(results, 0.0, 0.0, 10.0)

        assertEquals(2, summaries.size)
        assertEquals(
            setOf(NationalCoverage.MODEL_SCORE_100_HIGH, NationalCoverage.MODEL_PENALTY_LOW),
            summaries.map { it.model }.toSet()
        )
        assertEquals(95.0, summaries.single { it.model == NationalCoverage.MODEL_SCORE_100_HIGH }.average!!, 0.0)
        assertEquals(4.0, summaries.single { it.model == NationalCoverage.MODEL_PENALTY_LOW }.average!!, 0.0)
    }

    @Test
    fun nativeAndUnknownResultsAreNotAveragedOrRanked() {
        val results = listOf(
            result(
                place("pass", Place.NO_SCORE, nativeResult = "Pass"),
                NationalCoverage.MODEL_PASS_FAIL
            ),
            result(place("unresolved", 88), NationalCoverage.MODEL_UNKNOWN)
        )

        val summaries = NearbyScoreInsights.summarize(results, 0.0, 0.0, 10.0)
        val pass = summaries.single { it.model == NationalCoverage.MODEL_PASS_FAIL }
        val unknown = summaries.single { it.model == NationalCoverage.MODEL_UNKNOWN }

        assertNull(pass.average)
        assertNull(pass.best)
        assertNull(pass.worst)
        assertEquals(listOf(NearbyScoreInsights.Outcome("Pass", 1)), pass.outcomes)
        assertNull(unknown.average)
        assertNull(unknown.best)
        assertNull(unknown.worst)
        assertTrue(unknown.buckets.isEmpty())
        assertEquals(listOf(NearbyScoreInsights.Outcome("Unresolved score scale", 1)), unknown.outcomes)
    }

    private fun result(place: Place, model: String) =
        NearbyScoreInsights.Result(place, model)

    private fun place(
        id: String,
        score: Int,
        lat: Double? = 0.0,
        lng: Double? = 0.0,
        nativeResult: String = "",
        accepted: Boolean = lat != null && lng != null
    ) = Place(
        id = id,
        name = id,
        address = "",
        city = "",
        zip = "",
        county = "",
        score = score,
        date = "",
        source = "",
        lat = lat,
        lng = lng,
        geoStatus = if (accepted) Place.STATUS_ACCEPTED else Place.STATUS_LEGACY,
        nativeResult = nativeResult
    )
}
