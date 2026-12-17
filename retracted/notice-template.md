# Retracted: Atsusa samusa mo higan made: Statistical validation of a Japanese weather proverb across eight stations over 76 years

This is a non-peer-reviewed preprint submitted to EarthArXiv.

Mizuki Shirai, MHS. Specified Nonprofit Corporation Rehabilitation Collaboration, Suita, Osaka, Japan. reha-collab@manabu-lab.com

Retracted paper (version 1, and version 2, which added a notice of errors): Shirai M. Atsusa samusa mo higan made: Statistical validation of a Japanese weather proverb across eight stations over 76 years. EarthArXiv; 2026. Posted 23 March 2026. https://doi.org/10.31223/X5XZ0F

The proverb says that heat and cold last only until the equinox. The paper dated temperature transitions by change-point detection and segmented regression.

## Notice of Retraction

17 December 2026.

I retract this paper. Its conclusions that the proverb roughly fits autumn but not spring, and that this fit is declining, are not supported. The block bootstrap, said to confirm the results, was not valid: all resamples failed, making every P value zero. Change points lagged the equinox more in spring than autumn. The test ignored whether they came before or after the equinox; counting that, the difference is significant at {{first.counts.significant.signed_p|len}} stations, not {{first.counts.significant.distance_p|len}}. Pooled median offsets depend on settings the paper did not vary, two unreported: {{summary.grid.n_settings_autumn_offset_larger|f0}} of {{summary.grid.n_settings|f0}} settings reverse their order. The trend to later autumn transitions was significant at {{first.counts.significant.autumn_trend_p|len}} stations in the paper, and at {{summary.grid.n_autumn_trend_significant.min|f0}} to {{summary.grid.n_autumn_trend_significant.max|f0}} across the settings. Segmented regression placed most transitions before both equinoxes, with medians nearer in spring at {{summary.segmented.n_stations_spring_nearer|f0}} stations; the paper said autumn was nearer. These analyses cannot show which equinox fits better.

End of Notice.

Files: https://github.com/rehabilitation-collaboration/higan-temperature. Version 1 is under the tag v1.0-as-posted; its PDF, marked RETRACTED, is retracted/first-version-RETRACTED.pdf. The reanalysis is in v2/. No corrected paper has been posted. CORRECTIONS.md lists every item a December 2026 audit asked to fix.
