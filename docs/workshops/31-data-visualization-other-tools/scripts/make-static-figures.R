# Static-mode figures: raw and Lobanov-normalised Ohio vowel formants.
#
#   Rscript scripts/make-static-figures.R
#
# Input:  data/ohiovowels.csv (from the `vowels` package; see data/README.md)
# Output: figures/static-raw.{svg,png}
#         figures/static-normalized.{svg,png}
#         figures/static-combined.{svg,png}

suppressPackageStartupMessages({
  library(ggplot2)
  library(dplyr)
  library(patchwork)
  library(systemfonts)
})

dir.create("figures", showWarnings = FALSE)

try(
  systemfonts::register_font(
    "Albert Sans",
    plain  = "../../stylesheets/fonts/AlbertSans-400.ttf",
    bold   = "../../stylesheets/fonts/AlbertSans-700.ttf",
    italic = "../../stylesheets/fonts/AlbertSans-400.ttf"
  ),
  silent = TRUE
)

uzk_blue  <- "#005176"
uzk_coral <- "#ea564f"
uzk_muted <- "#547685"

theme_set(
  theme_minimal(base_family = "Albert Sans", base_size = 12) +
    theme(
      panel.grid.minor = element_blank(),
      plot.title.position = "plot",
      plot.title = element_text(face = "bold", size = rel(1.05)),
      plot.subtitle = element_text(colour = uzk_muted, size = rel(0.85)),
      plot.caption = element_text(colour = uzk_muted, size = rel(0.7)),
      legend.position = "bottom"
    )
)

ohio <- read.csv("data/ohiovowels.csv")
ohio$speaker <- factor(ohio$speaker, levels = c("JOHG09", "OHDMTV_M"))

# Lobanov normalisation: z-score each formant within each speaker.
ohio <- ohio |>
  group_by(speaker) |>
  mutate(
    F1z = as.numeric(scale(F1)),
    F2z = as.numeric(scale(F2))
  ) |>
  ungroup()

speaker_means <- ohio |>
  group_by(speaker) |>
  summarise(F1 = mean(F1), F2 = mean(F2), .groups = "drop")

raw_gap <- c(
  F1 = abs(diff(speaker_means$F1)),
  F2 = abs(diff(speaker_means$F2))
)
cat(sprintf(
  "Raw speaker means differ by %.0f Hz (F1) and %.0f Hz (F2)\n",
  raw_gap[["F1"]], raw_gap[["F2"]]
))

raw_plot <- ggplot(ohio, aes(F2, F1, colour = speaker)) +
  geom_point(size = 1.4, alpha = 0.55, stroke = 0) +
  stat_ellipse(level = 0.68, linewidth = 0.5, show.legend = FALSE) +
  scale_x_reverse() +
  scale_y_reverse() +
  scale_colour_manual(values = c(uzk_blue, uzk_coral)) +
  labs(
    title = "Raw formants",
    subtitle = "Two speakers occupy different regions",
    x = "F2 (Hz)", y = "F1 (Hz)", colour = NULL
  )

norm_plot <- ggplot(ohio, aes(F2z, F1z, colour = speaker)) +
  geom_point(size = 1.4, alpha = 0.55, stroke = 0) +
  stat_ellipse(level = 0.68, linewidth = 0.5, show.legend = FALSE) +
  scale_x_reverse() +
  scale_y_reverse() +
  scale_colour_manual(values = c(uzk_blue, uzk_coral)) +
  labs(
    title = "Lobanov-normalised formants",
    subtitle = "The same tokens, in speaker-internal z-scores",
    x = "F2 (z)", y = "F1 (z)", colour = NULL
  )

ggsave("figures/static-raw.svg", raw_plot, width = 5.2, height = 4.2, bg = "white")
ggsave("figures/static-raw.png", raw_plot, width = 5.2, height = 4.2, dpi = 220, bg = "white")
ggsave("figures/static-normalized.svg", norm_plot, width = 5.2, height = 4.2, bg = "white")
ggsave("figures/static-normalized.png", norm_plot, width = 5.2, height = 4.2, dpi = 220, bg = "white")

combined <- raw_plot + norm_plot +
  plot_annotation(
    caption = "vowels::ohiovowels - 447 tokens, 2 speakers, 25 vowel classes",
    theme = theme(plot.caption = element_text(colour = uzk_muted, size = 9))
  )

ggsave("figures/static-combined.svg", combined, width = 10, height = 4.6, bg = "white")
ggsave("figures/static-combined.png", combined, width = 10, height = 4.6, dpi = 220, bg = "white")

cat("Wrote figures/static-raw.*, figures/static-normalized.*, figures/static-combined.*\n")
