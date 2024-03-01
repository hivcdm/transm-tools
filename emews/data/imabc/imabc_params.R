algo.params <- list(
    extras = list(priors.path = ""),
    imabc.args = list(
        target_fun = NULL,
        ${PREV_RESULTS_DIR},
        N_start = 40000,
        # N_start=28,
        seed = 12345,
        latinHypercube = TRUE,
        N_centers = 10,
        Center_n = 1000,
        N_post = 1000,
        max_iter = 1,
        N_cov_points = 250,
        sample_inflate = 2,
        verbose = TRUE,
        output_tag = "timestamp",
        improve_method = "percentile"
    )
)