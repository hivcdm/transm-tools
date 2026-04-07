algo.params <- list(
    extras = list(priors.path = ""),
    imabc.args = list(
        target_fun = NULL,
        # previous_results_dir ="/data/escudero_lab/Lab/transm-continuation-test",
        N_start = 1000,
        # N_start=28,
        seed = 12345,
        latinHypercube = TRUE,
        N_centers = 10,
        Center_n = 100,
        N_post = 1000,
        max_iter = 5,
        N_cov_points = 50, # changed to 50 to increase the cadence of updates
        sample_inflate = 2,
        verbose = TRUE,
        output_tag = "timestamp"
    )
)