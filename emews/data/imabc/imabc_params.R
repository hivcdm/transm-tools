algo.params <- list(
    extras = list(priors.path = ""),
    imabc.args = list(
        target_fun = NULL,
        ${PREV_RESULTS_DIR},
        N_start = 1000,
        # N_start=28,
        seed = 12345,
        latinHypercube = TRUE,
        N_centers = 10,
        Center_n = 100,
        N_post = 1000,
        max_iter = 2,
        N_cov_points = 100,
        sample_inflate = 2,
        verbose = TRUE,
        output_tag = "timestamp"
    )
)