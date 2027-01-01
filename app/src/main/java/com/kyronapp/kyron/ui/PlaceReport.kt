package com.kyronapp.kyron.ui

import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import com.kyronapp.kyron.data.Inspection
import com.kyronapp.kyron.data.NationalCoverage
import com.kyronapp.kyron.data.Place
import com.kyronapp.kyron.data.Regions
import com.kyronapp.kyron.source.SourceRegistry

data class PlaceReport(
    val subject: String,
    val body: String,
    val agencyName: String
) {
    val fullText: String get() = "$subject\n\n$body"
}

data class PlaceReportSource(
    val agencyName: String,
    val agencyWebsite: String = ""
)

object PlaceReportComposer {

    fun attributionFor(
        place: Place,
        jurisdictions: List<NationalCoverage.Jurisdiction>
    ): PlaceReportSource {
        val jurisdiction = NationalCoverage.byState(jurisdictions, place.state)
        val registrySource = jurisdiction?.let { matchingSource(it, place.source) }
        if (registrySource != null && registrySource.agency.isNotBlank()) {
            return PlaceReportSource(registrySource.agency, registrySource.website)
        }

        SourceRegistry.byId(place.source)?.displayName
            ?.takeIf { it.isNotBlank() }
            ?.let { return PlaceReportSource(it) }

        val namedFallback = reportSourceDisplayName(place.source)
        if (namedFallback.isNotBlank() && namedFallback != place.source) {
            val fallbackWebsite = jurisdiction?.sources?.singleOrNull()?.website.orEmpty()
            return PlaceReportSource(namedFallback, fallbackWebsite)
        }

        val onlyRegistrySource = jurisdiction?.sources?.singleOrNull()
        if (onlyRegistrySource != null && onlyRegistrySource.agency.isNotBlank()) {
            return PlaceReportSource(onlyRegistrySource.agency, onlyRegistrySource.website)
        }

        return PlaceReportSource(place.source.ifBlank { "the publishing public agency" })
    }

    fun compose(
        place: Place,
        inspection: Inspection?,
        source: PlaceReportSource
    ): PlaceReport {
        val inspectionDate = inspection?.date?.takeIf { it.isNotBlank() }
            ?: place.date.takeIf { it.isNotBlank() }
            ?: "No inspection date shown"
        val result = when {
            inspection?.hasNumericScore == true -> "Score ${inspection.score}"
            inspection?.nativeResult?.isNotBlank() == true -> inspection.nativeResult
            place.hasNumericScore -> "Score ${place.score}"
            place.nativeResult.isNotBlank() -> place.nativeResult
            else -> "No inspection result shown"
        }
        val subject = "Possible inspection listing correction: ${oneLine(place.name)}"
        val body = buildString {
            appendLine("Please review this possible problem with a public restaurant inspection listing.")
            appendLine()
            appendLine("Restaurant: ${oneLine(place.name)}")
            appendLine("Address: ${oneLine(place.fullAddress())}")
            appendLine("Place identifier: ${oneLine(place.id)}")
            appendLine("Source agency: ${oneLine(source.agencyName)}")
            appendLine("Source ID: ${oneLine(place.source)}")
            appendLine("Inspection date shown: ${oneLine(inspectionDate)}")
            appendLine("Result shown: ${oneLine(result)}")
            if (!place.detailUrl.isNullOrBlank()) {
                appendLine("Official inspection record: ${place.detailUrl}")
            }
            if (source.agencyWebsite.isNotBlank()) {
                appendLine("Agency website: ${source.agencyWebsite}")
            }
            appendLine()
            appendLine("What is wrong with this listing?")
            appendLine()
            appendLine()
            appendLine("Kyron displays public inspection records as published by ${oneLine(source.agencyName)}. This report was prepared because the user tapped Report a problem; Kyron did not send it automatically.")
        }.trimEnd()
        return PlaceReport(subject, body, source.agencyName)
    }

    private fun reportSourceDisplayName(source: String): String = when (source) {
        "SCDA" -> "South Carolina Department of Agriculture — Retail Food Safety"
        else -> Regions.sourceDisplayName(source)
    }

    private fun matchingSource(
        jurisdiction: NationalCoverage.Jurisdiction,
        placeSource: String
    ): NationalCoverage.Source? {
        val key = normKey(placeSource)
        val prefix = jurisdiction.state.lowercase() + "-"
        return jurisdiction.sources.firstOrNull {
            normKey(it.id) == key || normKey(it.id.removePrefix(prefix)) == key
        }
    }

    private fun normKey(value: String): String =
        value.uppercase().filter { it in 'A'..'Z' || it in '0'..'9' }

    private fun oneLine(value: String): String =
        value.replace(Regex("""\s+"""), " ").trim()
}

object PlaceReportSharer {

    fun sendIntent(report: PlaceReport): Intent = Intent(Intent.ACTION_SEND).apply {
        type = "text/plain"
        putExtra(Intent.EXTRA_SUBJECT, report.subject)
        putExtra(Intent.EXTRA_TEXT, report.body)
    }

    fun hasHandler(packageManager: PackageManager, intent: Intent): Boolean = runCatching {
        if (Build.VERSION.SDK_INT >= 33) {
            packageManager.queryIntentActivities(
                intent,
                PackageManager.ResolveInfoFlags.of(PackageManager.MATCH_DEFAULT_ONLY.toLong())
            )
        } else {
            @Suppress("DEPRECATION")
            packageManager.queryIntentActivities(intent, PackageManager.MATCH_DEFAULT_ONLY)
        }.isNotEmpty()
    }.getOrDefault(false)
}
