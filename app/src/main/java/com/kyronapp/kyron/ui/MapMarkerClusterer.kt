package com.kyronapp.kyron.ui

import kotlin.math.floor

internal object MapMarkerClusterer {
    data class Point<T>(
        val x: Float,
        val y: Float,
        val id: String,
        val value: T
    )

    data class Group<T>(
        val representative: Point<T>,
        val members: List<Point<T>>
    )

    private data class Cell(val x: Int, val y: Int)

    fun <T> shouldShowMemberPicker(
        points: List<Point<T>>,
        canZoomIn: Boolean
    ): Boolean {
        if (points.size < 2) return false
        if (!canZoomIn) return true
        val first = points.first()
        return points.all { it.x == first.x && it.y == first.y }
    }

    fun <T> cluster(points: List<Point<T>>, minSpacingPx: Float): List<Group<T>> {
        require(minSpacingPx.isFinite() && minSpacingPx > 0f)
        require(points.all { it.x.isFinite() && it.y.isFinite() })
        require(points.map { it.id }.distinct().size == points.size)
        if (points.isEmpty()) return emptyList()

        val ordered = points.sortedWith(
            compareBy<Point<T>> { it.id }.thenBy { it.x }.thenBy { it.y }
        )
        val parent = IntArray(ordered.size) { it }
        val rank = IntArray(ordered.size)

        fun root(index: Int): Int {
            var current = index
            while (parent[current] != current) {
                parent[current] = parent[parent[current]]
                current = parent[current]
            }
            return current
        }

        fun join(first: Int, second: Int) {
            val firstRoot = root(first)
            val secondRoot = root(second)
            if (firstRoot == secondRoot) return
            when {
                rank[firstRoot] < rank[secondRoot] -> parent[firstRoot] = secondRoot
                rank[firstRoot] > rank[secondRoot] -> parent[secondRoot] = firstRoot
                else -> {
                    parent[secondRoot] = firstRoot
                    rank[firstRoot]++
                }
            }
        }

        val minSpacingSquared = minSpacingPx * minSpacingPx
        val buckets = HashMap<Cell, MutableList<Int>>()
        for (index in ordered.indices) {
            val point = ordered[index]
            val cell = Cell(
                floor(point.x / minSpacingPx).toInt(),
                floor(point.y / minSpacingPx).toInt()
            )
            for (dx in -1..1) {
                for (dy in -1..1) {
                    buckets[Cell(cell.x + dx, cell.y + dy)]?.forEach { neighbor ->
                        val other = ordered[neighbor]
                        val xDistance = point.x - other.x
                        val yDistance = point.y - other.y
                        if (xDistance * xDistance + yDistance * yDistance < minSpacingSquared) {
                            join(index, neighbor)
                        }
                    }
                }
            }
            buckets.getOrPut(cell) { mutableListOf() }.add(index)
        }

        val groups = LinkedHashMap<Int, MutableList<Point<T>>>()
        ordered.indices.forEach { index ->
            groups.getOrPut(root(index)) { mutableListOf() }.add(ordered[index])
        }
        return groups.values
            .map { members -> Group(members.first(), members) }
            .sortedBy { it.representative.id }
    }
}
