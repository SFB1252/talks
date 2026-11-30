# Prepare the open datasets used in the Workshop 31 decks.
#
# The data come from two CRAN packages and are redistributed here as plain
# CSV so that the decks and the helper scripts rebuild offline.
#
#   Rscript scripts/prepare-open-data.R
#
# Run from the workshop folder (docs/workshops/31-data-visualization-other-tools).

options(timeout = 300)

outdir <- file.path("data")
dir.create(outdir, showWarnings = FALSE)

repos <- "https://cloud.r-project.org"
ap <- available.packages(repos = repos)

wanted <- c("vowels", "languageR")
versions <- ap[wanted, "Version"]

tmp <- tempfile("vizdata-")
dir.create(tmp)

for (pkg in wanted) {
  tarball <- sprintf("%s_%s.tar.gz", pkg, versions[[pkg]])
  url <- sprintf("https://cran.r-project.org/src/contrib/%s", tarball)
  dest <- file.path(tmp, tarball)
  message("Downloading ", url)
  utils::download.file(url, dest, mode = "wb", quiet = TRUE)
  utils::untar(dest, exdir = tmp)
}

# Ohio vowel formants: 447 tokens, 2 speakers, 25 vowel classes.
load(file.path(tmp, "vowels", "data", "ohiovowels.rda"))
write.csv(ohiovowels, file.path(outdir, "ohiovowels.csv"), row.names = FALSE)

# English lexical decision: 1,659 trials, 21 subjects, 79 words.
load(file.path(tmp, "languageR", "data", "lexdec.rda"))
lexdec <- lexdec[, c(
  "Subject", "RT", "Trial", "Sex", "NativeLanguage", "Correct",
  "PrevType", "Word", "Frequency", "Length", "Class"
)]
write.csv(lexdec, file.path(outdir, "lexdec.csv"), row.names = FALSE)

unlink(tmp, recursive = TRUE)

message("Wrote ", file.path(outdir, "ohiovowels.csv"))
message("Wrote ", file.path(outdir, "lexdec.csv"))
message("Package versions: ",
  paste(sprintf("%s %s", wanted, versions), collapse = ", "))
