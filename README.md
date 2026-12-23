# HandoffProof

GenVM v0.4 prototype for grant reviewers checking an agreed GitHub repository transfer. Anyone may declare an expected target. This does not represent consent, admin rights or a legal agreement.

Call register("demo","1506676291","999") to pin a public repository and a hypothetical target account ID. Use an agreed real ID in practice. Call review(key) after at least 300 seconds. Anyone may pay for a review. Read get_case(key,"latest") or use "0" for the baseline and decimal indices for subsequent observations. The path field always describes the baseline. observed contains the current owner ID and path.

Validators compare the repository by numeric ID and current canonical path against the same GitHub authority. strict_eq covers the normalized owner and path or null. Unavailable evidence, inconsistent identities and rate limits interrupt the confirmation sequence. Two consecutive target observations at least five minutes apart yield CONFIRMED. They cannot establish continuous ownership. Later observations can supersede that finding. Records do not refresh automatically.

Run python -B -m unittest -v test_handoff. Both JSON files are selected public fields obtained using authenticated GitHub reads after an anonymous rate limit. The contract uses anonymous requests. Unit tests simulate transfers, divergence and elapsed time. See below for live observations.

## StudioNet

Contract 0x932d6c5511fAB9C489D15BF1c90978F7A02dC3cf

Read get_case with key 0xb881302bcb6ae971489a03ef27fcdd0c8338fce7-readonlydemo and index 0, 1 or latest as strings. REGISTERED and UNCHANGED were observed 344 seconds apart. Target 999 is illustrative. No ownership change was requested. GitHub availability may vary.

- [deploy](https://explorer-studio.genlayer.com/transactions/0xaef182936b4c8ab9955d7d3a1c0819aaaa198de148e8c8d627364b7191746656)
- [register](https://explorer-studio.genlayer.com/transactions/0x074bbc3ee9f11f2912a128f237c4435e87e21b55c25f94d81462f43de94b3807)
- [review](https://explorer-studio.genlayer.com/transactions/0x4b89e59bb07679b121efcdb5b0eb25e070fb0232d52aeab2766e20451d842c85)

With genlayer-py 0.19.0, python studio.py audit reads the stored cases. Run mode requires an empty evidence path and spends test funds.

## Live rename test

A separate public fixture changed from dldw1314/handoffproof-demo-643389e7 to [dldw1314/handoffproof-renamed-643389e7](https://github.com/dldw1314/handoffproof-renamed-643389e7). Repository ID 1507973632 and owner ID 79586131 stayed constant. The observations were 344 seconds apart. No transfer occurred. See rename-evidence.json.

Call get_case with key 0x87ac1a1572600817540f61d24bf899b60d0d0aa6-rename and index "0" for REGISTERED or "1" for RENAMED.

- [register](https://explorer-studio.genlayer.com/transactions/0x5a2753ef786d802af51c752645760d41b6f6d236f73898064dd1a2bb4dd2db61)
- [review](https://explorer-studio.genlayer.com/transactions/0xfa0d351f5eb167b288c069dfbedac47b66c24f65cfe5a0c9a2309caab63a0235)
