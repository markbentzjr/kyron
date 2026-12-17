package com.kyronapp.kyron.data

import java.util.Locale
import kotlin.math.asin
import kotlin.math.cos
import kotlin.math.sin
import kotlin.math.sqrt

/** Latest inspection summaries for geocoded places around a chosen center. */
object NearbyScoreInsights {

    data class Result(val place: Place, val model: String)
    data class Bucket(val label: String, val count: Int)
    data class Outcome(val label: String, val count: Int)
    data class Summary(
        val model: String,
        val sampleCount: Int,
        val average: Double?,
        val best: Place?,
        val worst: Place?,
        val buckets: List<Bucket>,
        val outcomes: List<Outcome>
    )

    private const val EARTH_RADIUS_MILES = 3958.7613

    fun summarize(
        results: List<Result>,
        centerLat: Double,
        centerLng: Double,
        radiusMiles: Double
    ): List<Summary> {
        if (!validCoordinate(centerLat, centerLng) ||
            !radiusMiles.isFinite() ||
            radiusMiles < 0.0
        ) {
            return emptyList()
        }

        val nearby = results.asSequence()
            .filter { result ->
                val place = result.place
                place.hasRealLocation &&
                    place.lat?.let { lat ->
                        place.lng?.let { lng ->
                            validCoordinate(lat, lng) &&
                                milesBetween(centerLat, centerLng, lat, lng) <= radiusMiles
                        }
                    } == true
            }
            .groupBy { it.model.ifBlank { NationalCoverage.MODEL_UNKNOWN } }

        return nearby.toSortedMap().mapNotNull { (model, entries) ->
            val places = entries.map { it.place }
            if (NationalCoverage.isNumeric(model)) {
                numericSummary(model, places)
            } else {
                outcomeSummary(model, places)
            }
        }
    }

    private fun numericSummary(model: String, places: List<Place>): Summary? {
        val scored = places.filter { it.hasNumericScore }
        if (scored.isEmpty()) return null

        val bestComparator: Comparator<Place>
        val worstComparator: Comparator<Place>
        val nameOrder = compareBy<Place> { it.name.lowercase(Locale.ROOT) }.thenBy { it.id }
        if (model == NationalCoverage.MODEL_PENALTY_LOW) {
            bestComparator = compareBy<Place> { it.score }.then(nameOrder)
            worstComparator = compareByDescending<Place> { it.score }.then(nameOrder)
        } else {
            bestComparator = compareByDescending<Place> { it.score }.then(nameOrder)
            worstComparator = compareBy<Place> { it.score }.then(nameOrder)
        }

        val bands = NationalCoverage.bands(model).filterNot { it == "All scores" }
        val buckets = bands.map { band ->
            Bucket(
                label = band,
                count = scored.count { place ->
                    NationalCoverage.bandMatches(model, band, place.score)
                }
            )
        }

        return Summary(
            model = model,
            sampleCount = scored.size,
            average = scored.map { it.score.toDouble() }.average(),
            best = scored.minWithOrNull(bestComparator),
            worst = scored.minWithOrNull(worstComparator),
            buckets = buckets,
            outcomes = emptyList()
        )
    }

    private fun outcomeSummary(model: String, places: List<Place>): Summary? {
        val counts = sortedMapOf<String, Int>()
        places.forEach { place ->
            val nativeResult = place.nativeResult.trim()
            when {
                nativeResult.isNotEmpty() -> counts[nativeResult] = (counts[nativeResult] ?: 0) + 1
                model == NationalCoverage.MODEL_UNKNOWN && place.hasNumericScore ->
                    counts["Unresolved score scale"] = (counts["Unresolved score scale"] ?: 0) + 1
            }
        }
        if (counts.isEmpty()) return null
        return Summary(
            model = model,
            sampleCount = counts.values.sum(),
            average = null,
            best = null,
            worst = null,
            buckets = emptyList(),
            outcomes = counts.map { (label, count) -> Outcome(label, count) }
        )
    }

    private fun validCoordinate(latitude: Double, longitude: Double): Boolean =
        latitude.isFinite() && longitude.isFinite() &&
            latitude in -90.0..90.0 && longitude in -180.0..180.0

    private fun milesBetween(lat1: Double, lng1: Double, lat2: Double, lng2: Double): Double {
        val dLat = Math.toRadians(lat2 - lat1)
        val dLng = Math.toRadians(lng2 - lng1)
        val a = sin(dLat / 2.0) * sin(dLat / 2.0) +
            cos(Math.toRadians(lat1)) * cos(Math.toRadians(lat2)) *
            sin(dLng / 2.0) * sin(dLng / 2.0)
        val centralAngle = 2.0 * asin(sqrt(a.coerceIn(0.0, 1.0)))
        return EARTH_RADIUS_MILES * centralAngle
    }
}
