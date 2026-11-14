# The three opening pictures of lecture 16b: Rscript animations/figures_16b_intro.R
# Writes lectures/media/tree-triage.png, tree-which-question.png, tree-leaf-number.png
library(grid)
navy <- "#002f57"; gold <- "#b8860b"; muted <- "#6b7785"; pale <- "#eef2f6"
ff <- "Libre Franklin"
open <- function(name) { ragg::agg_png(file.path("lectures/media", name), 1760, 840, res = 200, background = "white"); grid.newpage() }
box <- function(x, y, w, h, label, fill = navy, col = "white", size = 13, border = NA, face = "bold") {
  grid.roundrect(x, y, w, h, r = unit(0.08, "snpc"), gp = gpar(fill = fill, col = border, lwd = 2))
  grid.text(label, x, y, gp = gpar(col = col, fontfamily = ff, fontsize = size, fontface = face, lineheight = 1.05))
}
edge <- function(x0, y0, x1, y1, label, side = -1) {
  grid.segments(x0, y0, x1, y1, gp = gpar(col = navy, lwd = 2.5))
  grid.text(label, (x0 + x1) / 2 + side * 0.035, (y0 + y1) / 2 + 0.02, gp = gpar(col = muted, fontfamily = ff, fontsize = 12, fontface = "bold"))
}
dots <- function(x, y, filled, labels = NULL, gap = 0.042, r = 0.016) {
  n <- length(filled); xs <- x + (seq_len(n) - (n + 1) / 2) * gap
  for (i in seq_len(n)) {
    grid.circle(xs[i], y, r = unit(r, "npc"), gp = gpar(fill = if (filled[i]) gold else "white", col = if (filled[i]) gold else navy, lwd = 2.5))
    if (!is.null(labels)) grid.text(labels[i], xs[i], y, gp = gpar(col = navy, fontfamily = ff, fontsize = 12, fontface = "bold"))
  }
}
note <- function(x, y, label, col = navy, size = 12, face = "bold") grid.text(label, x, y, gp = gpar(col = col, fontfamily = ff, fontsize = size, fontface = face))

# 1 · triage
open("tree-triage.png")
edge(0.42, 0.80, 0.22, 0.56, "yes", -1); edge(0.42, 0.80, 0.62, 0.56, "no", 1)
edge(0.62, 0.50, 0.45, 0.22, "yes", -1); edge(0.62, 0.50, 0.80, 0.22, "no", 1)
box(0.42, 0.84, 0.26, 0.16, "Chest pain?")
box(0.62, 0.52, 0.26, 0.16, "Older than 65?")
box(0.22, 0.52, 0.22, 0.16, "RED\nseen now", fill = "#b3261e", size = 12)
box(0.45, 0.18, 0.22, 0.16, "YELLOW\nseen within the hour", fill = "#e0a800", col = navy, size = 12)
box(0.80, 0.18, 0.22, 0.16, "GREEN\nwaits", fill = "#2e7d32", size = 12)
dev.off()

# 2 · which question first
open("tree-which-question.png")
panel <- function(cx, question, left, right, ltxt, rtxt, verdict, good) {
  dots(cx, 0.90, c(rep(TRUE, 5), rep(FALSE, 5)), gap = 0.036)
  grid.segments(cx, 0.85, cx, 0.80, gp = gpar(col = navy, lwd = 2.5))
  box(cx, 0.72, 0.36, 0.14, question)
  edge(cx, 0.65, cx - 0.11, 0.50, "yes", -1); edge(cx, 0.65, cx + 0.11, 0.50, "no", 1)
  for (s in c(-1, 1)) grid.roundrect(cx + s * 0.11, 0.42, 0.20, 0.15, r = unit(0.08, "snpc"), gp = gpar(fill = pale, col = NA))
  dots(cx - 0.11, 0.42, left, gap = 0.036); dots(cx + 0.11, 0.42, right, gap = 0.036)
  note(cx - 0.11, 0.29, ltxt, muted, 11, "plain"); note(cx + 0.11, 0.29, rtxt, muted, 11, "plain")
  note(cx, 0.14, verdict, if (good) gold else muted, 14)
}
panel(0.26, "Glucose above 125?", c(T, T, T, T, F), c(T, F, F, F, F), "4 of 5 diabetic", "1 of 5 diabetic", "Two groups, almost one colour each", TRUE)
panel(0.74, "Older than 50?", c(T, T, T, F, F), c(T, T, F, F, F), "3 of 5 diabetic", "2 of 5 diabetic", "Two groups, still mixed", FALSE)
grid.segments(0.5, 0.08, 0.5, 0.95, gp = gpar(col = "#d5dbe1", lwd = 1.5))
dev.off()

# 3 · the leaf says a number
open("tree-leaf-number.png")
cx <- 0.5
dots(cx, 0.90, rep(FALSE, 8), c(3, 4, 3, 5, 8, 9, 7, 12), gap = 0.062, r = 0.026)
note(cx + 0.33, 0.90, "days in hospital", muted, 11, "plain")
grid.segments(cx, 0.83, cx, 0.78, gp = gpar(col = navy, lwd = 2.5))
box(cx, 0.70, 0.32, 0.14, "Older than 70?")
edge(cx, 0.63, cx - 0.20, 0.50, "no", -1); edge(cx, 0.63, cx + 0.20, 0.50, "yes", 1)
for (s in c(-1, 1)) grid.roundrect(cx + s * 0.20, 0.41, 0.32, 0.17, r = unit(0.08, "snpc"), gp = gpar(fill = pale, col = NA))
dots(cx - 0.20, 0.41, rep(FALSE, 4), c(3, 4, 3, 5), gap = 0.062, r = 0.026)
dots(cx + 0.20, 0.41, rep(FALSE, 4), c(8, 9, 7, 12), gap = 0.062, r = 0.026)
note(cx - 0.20, 0.22, "the leaf says: 3.75 days", gold, 15); note(cx + 0.20, 0.22, "the leaf says: 9 days", gold, 15)
note(cx - 0.20, 0.13, "(3 + 4 + 3 + 5) / 4", muted, 11, "plain"); note(cx + 0.20, 0.13, "(8 + 9 + 7 + 12) / 4", muted, 11, "plain")
dev.off()
