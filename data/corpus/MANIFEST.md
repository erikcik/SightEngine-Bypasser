# data/corpus — hardening retrain corpus

The real/fake corpus behind the frozen-backbone break-and-recover retrain
(`bench/retrain.py` → the SDXL-standard run's `harden_results.json`). It is
**separate from the 20 sweep subjects** and must not overlap them.

## Sources and licences (stated honestly)

| class | source | licence | note |
|---|---|---|---|
| real | `microsoft/cats_vs_dogs` (Hugging Face) | Microsoft Research — research use only | real photographs; redistribution for research. Not CC. |
| fake | `poloclub/diffusiondb`, `images/part-000001.zip`, members `names[40:]` | CC0-1.0 | Stable-Diffusion generations; the `[40:]` slice keeps the retrain set disjoint from the sweep subjects (first 20 distinct). |

All 200 images have a clear (if research-use) licence, so none were withheld.

## Split (per class)

- **80 train + 20 test** for each of `real` and `fake` (160 train, 40 test overall).
- Selection: first `N` images per source with min side ≥ 224 px; index 0000–0019 → `test/`, 0020–0099 → `train/`. `bench/build_corpus.py` is the script that built this directory; rebuilt on 2026-12-22, its 100 fake files match the hashes below byte for byte (the real half streams from the Hub and was not re-checked).
- Both classes are re-encoded to JPEG q95 on save; the sha256 below is of the file in this directory.

## Reproduce the retrain

```bash
PYTHONPATH=. <venv>/bin/python -m bench.retrain \
    --corpus data/corpus \
    --out results/open-organika-sdxl-detector-20261222-postfix/harden_results.json
```

## Files (sha256)

| file | bytes | sha256 |
|---|---|---|
| `train/real/real_0020.jpg` | 46240 | `54906264368579742d7dd656f2e1f0a59c704fb5dd0ee3bc52e8d69cb3436dde` |
| `train/real/real_0021.jpg` | 54574 | `d24a4856081079dd03c86dc063a3d2c7a9f17134e505e1e922644cefd344c51b` |
| `train/real/real_0022.jpg` | 79206 | `d5dfa58c06de6c8942a5a9e2788781a00a92b0a9f7aa3346e323cb0e4f34c3c9` |
| `train/real/real_0023.jpg` | 58540 | `34faf8f361021dd0f2ca621e715c6a30d1908d7260635a3e4c3f36424cceeb71` |
| `train/real/real_0024.jpg` | 15733 | `e63f1c5c9be8c2102376c61bfb1071d2994fac869a4a2e9f27bb45553c79ee83` |
| `train/real/real_0025.jpg` | 50892 | `7a6c2b9ad05eed27bf0f9b57b8d009332ab50a318fbff9da6c70cf75f966136c` |
| `train/real/real_0026.jpg` | 76212 | `fd01a8bf2b4914a0355c1ff1cdb198156fe81769fd2aa663c611accc97a73797` |
| `train/real/real_0027.jpg` | 46039 | `6fe318f54b5f501a8d362c2428349d7b817e38c11f21789e55f6277d07e18c4b` |
| `train/real/real_0028.jpg` | 11631 | `97d3c93e3a02595417de4f1c857587174184a43e8dc54a05fa1270f98ca6e3d1` |
| `train/real/real_0029.jpg` | 28394 | `b610ea1a5f9ad8ef2c82a18a33a371497221a6800c42115387cdfc178ae06592` |
| `train/real/real_0030.jpg` | 74199 | `4323064d5096d2fcc46735528ff872232bd298ca6261b58c86ecce4a77668861` |
| `train/real/real_0031.jpg` | 41996 | `53dd62211f813d189e02f5b6c8e85ff3bc0645f369c2d8eda928afafe944a3f8` |
| `train/real/real_0032.jpg` | 26447 | `6524765d72b4b51b74366fd163cf88b2ceef175356a95a407e14018e1043c887` |
| `train/real/real_0033.jpg` | 52094 | `d8dfbda35c9e9d9572b3776fd2047c14add8488a5a35da621735b88b9f4f702f` |
| `train/real/real_0034.jpg` | 61985 | `274a8e1d3b312298abeab788f94ecea7a653702f9fd0efba451e5a1bc3279cf6` |
| `train/real/real_0035.jpg` | 19537 | `6d9ec74448adaab243719df713bd6ed5a56c7a122953e74ab01e42944854d14c` |
| `train/real/real_0036.jpg` | 33701 | `9b63481a35c4a98ff1d3c946c4a8029e668b9bd5d18905afd82184b5a7fd852c` |
| `train/real/real_0037.jpg` | 80822 | `59adb60894937d469de2809ba540b6ab209b383df44e662ba8387332ce3f9ef3` |
| `train/real/real_0038.jpg` | 47353 | `a042383708686461662124c66374837921c9462d7a616b72173baa11ca9b6fa4` |
| `train/real/real_0039.jpg` | 37483 | `4d455e20bb6abb5db72b8fe5c5f324d0b8b965d19f0882535a8ae3d78a10081d` |
| `train/real/real_0040.jpg` | 38427 | `8558b0dc96c20fcb99f796acad8df085aef795617ee3d2bda619dd6a394a407f` |
| `train/real/real_0041.jpg` | 64056 | `0549683077cb3c1d13ac92c7ba639c363269c991904f0b65f2b225acc872caf3` |
| `train/real/real_0042.jpg` | 32771 | `570f3eae68e7bb9b3038f65e96a67b00c8a550643c0b1f32d22baea63cfee4a0` |
| `train/real/real_0043.jpg` | 48632 | `a77856c51e882e9ce87941a4d1204830275aa6dbf79866437f6b3201fd33b2fb` |
| `train/real/real_0044.jpg` | 43965 | `ec1949dea47d6955711d541fe159fef31335341c0a3340f0add34fd5c3d956e1` |
| `train/real/real_0045.jpg` | 50700 | `d2f18e204f89ad14c773d90723b70124423ce3fb56477dcc99b81b73c6c7a8f6` |
| `train/real/real_0046.jpg` | 39826 | `9c262f313bc6fdd2a28a50545bdf8e2e82cdb1d9efababa24a0bdf42081aa9ab` |
| `train/real/real_0047.jpg` | 20260 | `7dd1bfa327f2960bd6a82edb2dad9011be2bfa8a6bd92ee8ab2110b529cb1432` |
| `train/real/real_0048.jpg` | 65349 | `798926e80ca9c633fa76847a3f46998d2f56adb6d5fcfee5d2f34c2a8ecaa2e0` |
| `train/real/real_0049.jpg` | 67182 | `3f3fcb215eee43bb1403760dc035fb3231dea8e077f48b3f64ecdc61a4c3683a` |
| `train/real/real_0050.jpg` | 71679 | `48ec4a048c8ba04183e0eb8e1f47d1f75dee8ff268ec0f2b5993704f5f974a9a` |
| `train/real/real_0051.jpg` | 30765 | `66db5eb7a46ebd6777a126a77b93f4541fdd145d1f5c09abbe0adfaeaf2520ce` |
| `train/real/real_0052.jpg` | 53413 | `4b0794cc24710ef09873eba40cd38ad3d7ebb5f2fdaa9f4eb1b873af2b367d25` |
| `train/real/real_0053.jpg` | 68587 | `31b142b82020eb32cdf10d9a731ab4558c4bb91ba28d675652217f17cd90d85d` |
| `train/real/real_0054.jpg` | 50644 | `9c10c9f8921a7e84afc67b6db20a6697a09afdebe095e29ae8bc10b3384bb9bf` |
| `train/real/real_0055.jpg` | 20708 | `03c91c8aa158913f30644afddc7853a14b5136c59431b727b149dbb24903bc67` |
| `train/real/real_0056.jpg` | 27991 | `0d1b9e120ec86bc512b70a8c936b9d9097a58b9558f08f20e7a4e0e021512195` |
| `train/real/real_0057.jpg` | 69594 | `6cfa7ea5f1221cd33139105357757dd0ff4d9e7a0e19ffe2618667be174dfd20` |
| `train/real/real_0058.jpg` | 60444 | `5453fa8689d084597c34ed6109b1d957bab5491c1c5a518a31d3b154d79b929e` |
| `train/real/real_0059.jpg` | 48347 | `a1fa7972660119559dfe402504cb2751c2a556179cc96caa2b175d890bba6dda` |
| `train/real/real_0060.jpg` | 60221 | `73a288207e98f4cb021945d2970114d6afd192d6858fa98a8c1a8274f8e285f7` |
| `train/real/real_0061.jpg` | 42903 | `cecc8255e968e11aa6ee7abacbdf39b9898647a3bec232253ea56bc4c59deb28` |
| `train/real/real_0062.jpg` | 33071 | `d39f431d4a7c0cc0b9d74d928291e2268e24d42608c8861765ce4fc14e2d8493` |
| `train/real/real_0063.jpg` | 53130 | `e451711e5947f3ce473bde74571783ca70d7954855a2ac80350db689caaf30c0` |
| `train/real/real_0064.jpg` | 77138 | `556d7c4c2e7cdd2bfa5f7508b1e257a0f48fba781a2e3a295ca1c7c307fb69bf` |
| `train/real/real_0065.jpg` | 65498 | `323c683dffb4a06a99d2bacb7912548598b036a311a89d9688e19b0b332d5c3e` |
| `train/real/real_0066.jpg` | 31533 | `e409e3bc77c1b360d948f382b558fc7e85f44baf48bfc5a8b9aebc6d31d513b4` |
| `train/real/real_0067.jpg` | 34096 | `e8344fa96a311c82a8bd5a71f7b79ae3de67104cb3b62615380b9a2c564709c0` |
| `train/real/real_0068.jpg` | 43392 | `c7f61171dc7dade7930cdb67e1e64fe009d2a39368cc28a561df6cf5531316a1` |
| `train/real/real_0069.jpg` | 38334 | `4b24213e9c8ba6c01abeb24562f1e273c4a7e6a5872d05e50ee310b9c5262bae` |
| `train/real/real_0070.jpg` | 59772 | `e9d1054cecc7d4cc4fdcf4aa099b07eb3533bc54ae2e3b261dc56e1ac1ee3e76` |
| `train/real/real_0071.jpg` | 59655 | `ff320decf2f0db59c0f3ee18819ee3280f4fb21ce427d47bbd33e82a639fb004` |
| `train/real/real_0072.jpg` | 23537 | `c02ce6d0d57debadfce8c74d6f6dd314c11372f2440cb2da00c7e93a75450851` |
| `train/real/real_0073.jpg` | 64607 | `eac56dad670767db5fa6159cde13b2cb2368fa2331a53f0ab1816d8ff8401cad` |
| `train/real/real_0074.jpg` | 57601 | `73fab02d855279283c5e77a84bcf606cfdfc400da5dbdba97df8373d49eac574` |
| `train/real/real_0075.jpg` | 49226 | `9d33b028c008369688a5aa45b632079e9a75ae6830ca419629a7a8c33c817b18` |
| `train/real/real_0076.jpg` | 41893 | `4acf6ec15919da14f3d9e29fb8cf89f72f3a5e4a36fab9312dc040f8e398b068` |
| `train/real/real_0077.jpg` | 60621 | `fdc7bf0652471417dd2f8b2a3b0d171d5b967b451ed471e005e34d2b33f5057e` |
| `train/real/real_0078.jpg` | 71073 | `c1a64c33f8dbcabdb5eb464fe4e20dc3e84ba122a6038ccc51949eb612e25588` |
| `train/real/real_0079.jpg` | 42319 | `8fd1c2f1d6d3d3362cd9d6723033bd39e5019367bc11b3e6d29b0b77c5c6d7bb` |
| `train/real/real_0080.jpg` | 31339 | `92c0886543ae76aadfe45d6f524bb10e6d16f01086358ab8cedb6b5af838c39a` |
| `train/real/real_0081.jpg` | 42884 | `b9d462545d5ad7211dfbbefee71f9cc3437214b1dcc7a1fbed540b68c7d48460` |
| `train/real/real_0082.jpg` | 58684 | `cc6904ddd5ee8931d742a08912551d74bdf6e3cb7d72c9e78c780bd3fa8f3682` |
| `train/real/real_0083.jpg` | 39512 | `fcda5474322d2353444de23996b5298979e166de16f64d13e66330c5a76ea010` |
| `train/real/real_0084.jpg` | 65164 | `07ec5db151a24aac71f105de73bd44ebff631256c040ccf2fd9cadd4a801b44b` |
| `train/real/real_0085.jpg` | 29564 | `8cb7ddf3371902cc5d742be53d7a610eddb39614630a9954ca8e1f3e091c6b34` |
| `train/real/real_0086.jpg` | 39786 | `2ef9416d6a7dbefe4da8bfc8c06813e598f16f41fc3402382a17ddd5f6f1e652` |
| `train/real/real_0087.jpg` | 42450 | `c881e9245d23b533519f4c5195e3adceecfb5e15b614cbf2c3354e800888061e` |
| `train/real/real_0088.jpg` | 41351 | `a1351f142b28cf0fab64bfda183ded71c92bc8fc65c126892e2e825e2945b99d` |
| `train/real/real_0089.jpg` | 43892 | `735fd74f8023129f134c5def044164c08566d69f20ff6f41ca0fb542e77f37c6` |
| `train/real/real_0090.jpg` | 40537 | `0312ccbc331e290941f61178dbf0a32394e3608aa7bdf9fea19335f8c5e1d5c2` |
| `train/real/real_0091.jpg` | 43757 | `c994b4ec30aaaa512807a6006d54192ef2c4e78991539c5181dfc4a4ae5a958c` |
| `train/real/real_0092.jpg` | 54378 | `38a4c9eeae063abca82568076ba619dc0942bb6bccecdc36453a391c1faf9bb3` |
| `train/real/real_0093.jpg` | 83132 | `1a1d51470ea8c61c02f1f393c5b265351bc8aa6f594f4079c3c6570e3a9246ad` |
| `train/real/real_0094.jpg` | 49911 | `6fa31ce748b01cb6c4eb47a23919bef604bb82c980c2aa53af76b4e8df6687c1` |
| `train/real/real_0095.jpg` | 37033 | `584d040d837bd749d7dd12ed36a894b756f98d7145dc67b027b96411967f6075` |
| `train/real/real_0096.jpg` | 27956 | `2f9dda9340adb64b362d99498d5ede15194b326c61ceaa12b3524acb3f4e3ac2` |
| `train/real/real_0097.jpg` | 39623 | `448640cd7d87db5d6d9b9668613b6070bc70310296c1f92b6ce090eb3600296c` |
| `train/real/real_0098.jpg` | 43031 | `1353f2b3ba200d4cb80a3c7578218a32a44c34a70ef645d8f82b7557870d1bcb` |
| `train/real/real_0099.jpg` | 40402 | `1622de52f831f4092b721fc367578540ab3f236742e2c5f887f68b138c5e0b9f` |
| `train/fake/fake_0020.jpg` | 132146 | `b262b2e9c6138dbcbb4c992a09ff6bc3015878bed631adf7ad342595016d9df3` |
| `train/fake/fake_0021.jpg` | 135764 | `35c8aa7c2e37a604fda837b1f5b552a76c75f04250e54aff87c94f5f86fa218d` |
| `train/fake/fake_0022.jpg` | 149296 | `6be06f9dd05bbb991661bf92c704e73b81909ddf6e0a19d54c87f5113dff0546` |
| `train/fake/fake_0023.jpg` | 110074 | `e96dd9de411ed6e9606ba4507c17a1b68dc528b180186b8f18ee1209c8bb4234` |
| `train/fake/fake_0024.jpg` | 119686 | `3224026a7c9900c6ea7dbbcde186d3220755ce788f74fc1b876f97c02517e11c` |
| `train/fake/fake_0025.jpg` | 125059 | `a1f9894627fa0c460548a9e954c21adb730846636f60b1f0eeef8e35d6b03c0a` |
| `train/fake/fake_0026.jpg` | 139396 | `57946c8900024e339f7a69efba07495aa74ba41d446ce727656f167ed3f30969` |
| `train/fake/fake_0027.jpg` | 97345 | `e1bfdc3b4e25e7289f0d9d33e0169ee4b3bd61522d1fdf7c6d517b2ce57077fb` |
| `train/fake/fake_0028.jpg` | 161736 | `c3e3779cda1e9131cefd91e920a3991afd585b5d356ca6862a066bdfaea2eb42` |
| `train/fake/fake_0029.jpg` | 106266 | `14eb929c9df934cbaa6159341dee17b4c40c0b8b949653be73d16b91cf5a86e6` |
| `train/fake/fake_0030.jpg` | 211758 | `bd78c148279dc49256b5d99f5932c88675ceb9c579417dcba5b243dcb19edacf` |
| `train/fake/fake_0031.jpg` | 216987 | `2fc8f00158eacf21a15bd2fee4ccad1b092385c0373cf001ed5711e978f9f4f4` |
| `train/fake/fake_0032.jpg` | 143294 | `8026e63672ddc05c812f3ba11db6a7241ce337c05889f30086bf57035a232d14` |
| `train/fake/fake_0033.jpg` | 178693 | `cd089d4123ab005fc1872523896e62a9ed38156f116fc77a90cd5730ab563157` |
| `train/fake/fake_0034.jpg` | 312109 | `ba71f9242d22cfb7a3bf4023fbf91e29d1c72cb6b49f7041877f9ca5f7b1ca59` |
| `train/fake/fake_0035.jpg` | 134374 | `c5bc26f4b746e22013121a5f136a46ccd1a556439946677ed7c4670c87fc6132` |
| `train/fake/fake_0036.jpg` | 130419 | `efc8c4fbc624d82d173efe43e37edf7555adb31c41ed18cb848c33842cdadb05` |
| `train/fake/fake_0037.jpg` | 100508 | `53c1b428e4a8c165339beb732c644024d3b0477619c6da7f6e5e8cc75f2647eb` |
| `train/fake/fake_0038.jpg` | 148641 | `6e68de57be3c15c0f516c6e596bf4d09901e85928a53add4decdadfeda891147` |
| `train/fake/fake_0039.jpg` | 127957 | `05ee91db0840787d1f69906acee0e7d439f407645b276bb92b525d1010e7e06d` |
| `train/fake/fake_0040.jpg` | 21458 | `f5721a83d1057f936f6e8f26b93563f129272d4f6470b4a1006e37590208f318` |
| `train/fake/fake_0041.jpg` | 340622 | `2e1b814d794244880f31dd5d5a8f0f6e5ac608bed42515ba29249e618d064150` |
| `train/fake/fake_0042.jpg` | 174512 | `13c79838f0e785cbf5061149e92b3b99694360135b028429f7bf21af77732906` |
| `train/fake/fake_0043.jpg` | 126274 | `8b73c7dd5d64de34d66b9de55e2105723be73c503fb6801b8053df691a3d8e1e` |
| `train/fake/fake_0044.jpg` | 82294 | `d6e2fc0832a395e9bc317c121c026be72c6922c46e4b0b8fb2597267434fd65e` |
| `train/fake/fake_0045.jpg` | 110424 | `972c6536bf284246f368b0b034e26a6448c0c93dfea59121f2d21f0d79a933d3` |
| `train/fake/fake_0046.jpg` | 189560 | `aca367958cb37a420b14bca3a38cd3525019b1f7f07fc99f66706aad9092cd6c` |
| `train/fake/fake_0047.jpg` | 463603 | `028d8090869917f5c862cfbfdac49255a3df9617faa921f4231e1dae6c0aae99` |
| `train/fake/fake_0048.jpg` | 228093 | `c770562746c17284c004237fb35d96ef888cb8f282a813d1df3701e4cc56151f` |
| `train/fake/fake_0049.jpg` | 117453 | `4b261e0e1bb7a53e9dcd05dd2041cee5bf3f48a88ba8223df1149afba2d7d844` |
| `train/fake/fake_0050.jpg` | 123043 | `ed1c405521366a8f9252dd11fa0c24d37948b8d53557dbf7075b135d63028613` |
| `train/fake/fake_0051.jpg` | 294585 | `4e0e16eedd184c39d6b59fed9d1e99a70d87c230ebd67dc6da78b8e7057f57e4` |
| `train/fake/fake_0052.jpg` | 111238 | `b279bda84c5ad746eff70cba1839a82a550a9c855f8bb1c376f9b4906a7f4901` |
| `train/fake/fake_0053.jpg` | 220493 | `c82e514617110407ae42e8e2d0a8475a65d76d30baa885354b7f8b34e09cecb8` |
| `train/fake/fake_0054.jpg` | 145708 | `361d6b59f6a89eca27a2fdc5e3841c0f7725ceb493a8b21d779c48c04dbb3979` |
| `train/fake/fake_0055.jpg` | 29238 | `b26b71f7f58fa1652ce4e60e5ab2f1b9fd5e9209c5395a772a701428b43fe71a` |
| `train/fake/fake_0056.jpg` | 141105 | `8eff89b34d535a846d6ec0223d34230b3507fb0d5e577232f52309e6bb146535` |
| `train/fake/fake_0057.jpg` | 137572 | `a8e1e99bd51f41cb5c6389e67d70e129c4973123639901af896bee36b2fbdd3b` |
| `train/fake/fake_0058.jpg` | 24012 | `ef192cf9c351bcafd4f80b15803e4353507625aa16bbd5755a7c144958d6d867` |
| `train/fake/fake_0059.jpg` | 158550 | `aec055c4215570b187dca942be7b69f02471871bae7bbc50fd02c921073ab135` |
| `train/fake/fake_0060.jpg` | 225092 | `69312d26cbb41ea1c638c271c4ee6a4d53b7168cb72a07f3866c27fefe908621` |
| `train/fake/fake_0061.jpg` | 93041 | `f00499f813111329f21117bb8026a483b3999bc7c56bbf48f3250d8423a1a671` |
| `train/fake/fake_0062.jpg` | 277241 | `143b5d887fba34f3c10a7a5069b91fab5331a464d00ad4903d36ff79843a51c5` |
| `train/fake/fake_0063.jpg` | 120840 | `e4b02b0acd0f573d01123a2104957c0f1cacad97ec8e43b18f74e2fa91310768` |
| `train/fake/fake_0064.jpg` | 506727 | `440d73064cce5e2a44af702445664f1cb1567b413069754b688a31eec9a4ed36` |
| `train/fake/fake_0065.jpg` | 250950 | `cc0739a4b46670b44c93a5dc278e7aa1a9529e0352fe9520af08b40058ab0cdf` |
| `train/fake/fake_0066.jpg` | 155164 | `1dbbafac275394f83ff1ebd1867dd68275bf92cfc8783c3b931970f40a7489eb` |
| `train/fake/fake_0067.jpg` | 114410 | `450fca9b80552e24b2308dae83fc772d6544a61325db390239a07c008a03ab9d` |
| `train/fake/fake_0068.jpg` | 218983 | `729118b497a4d260da8f0c0971429924d5b6acbeb20be2977785a982d5f54c89` |
| `train/fake/fake_0069.jpg` | 121537 | `01a91737b73e8bbff7b035570c2eda48cdfcb9ae1400c1f66f659ea7f5e31c6c` |
| `train/fake/fake_0070.jpg` | 111938 | `027699f2c472d4a1c0843f383ba2189c5f488d2ef09a1ff0e39d74ab40b885c0` |
| `train/fake/fake_0071.jpg` | 96759 | `e51b4124f7631da33e7ee6c3081a7f5c9c641b4cb5bbae5ce5a3a4ab12eada7c` |
| `train/fake/fake_0072.jpg` | 245976 | `4acb0a9216b0e050bd402eab713c5cbc8be234d97e348e0e6f94783886ad4472` |
| `train/fake/fake_0073.jpg` | 112117 | `68f04feafc74d4c2d39da6fb2106501d875ff36faae4644a67006921ef061858` |
| `train/fake/fake_0074.jpg` | 88738 | `7650097991545ef53e0cca30fb1f51a6bcf9240e58bebcedae5b171e3bd74432` |
| `train/fake/fake_0075.jpg` | 219709 | `02f257d17ccf0121c3cc2c48da366c36635ccc2a91d67a8d20855b2b7845f4a4` |
| `train/fake/fake_0076.jpg` | 154174 | `5af02837b6846685bd395f70f3b8d9fc812b11cc423511d0dbbe598042ff673a` |
| `train/fake/fake_0077.jpg` | 144338 | `b620bdf6a3ace8cf918f5ee9471f4a728f4b2afab13897b3ce9e335ae1a2ada3` |
| `train/fake/fake_0078.jpg` | 124988 | `72493cdcca9c08bc3f09afe334e14c74a3826bd728eb5327952f0c7c52993381` |
| `train/fake/fake_0079.jpg` | 125344 | `a35660eeb5867ad25f9cbdaf01a48e5c78b8399ccb94d86317b8b82888e9532f` |
| `train/fake/fake_0080.jpg` | 100198 | `d3566e01a88b0d1e2346a3bde1785e292a2c2646295b10840fb1158706993d69` |
| `train/fake/fake_0081.jpg` | 107523 | `aec3f2dc5f1d88a48c1195620de0533cae819c92098904cd98052a32262dc546` |
| `train/fake/fake_0082.jpg` | 80876 | `c57a83a2ad6e9a2cfbaab997684f67a1a6a93231ebc6f7abd632ef50d76d3d13` |
| `train/fake/fake_0083.jpg` | 29631 | `1044b57dac9ef1c6f95852165ca017334b270863ec35af2914bb229fbb59d445` |
| `train/fake/fake_0084.jpg` | 122216 | `93ed31db4f796d5fc4e8c9bfb1a73023b58f4b8014fe22ba8b760726b9614c7d` |
| `train/fake/fake_0085.jpg` | 91655 | `2298f0b49178c3f9d65f7da6f28445ca99f5c0edcce20a0f06e11df5a652e14a` |
| `train/fake/fake_0086.jpg` | 167910 | `9ab916ad6c5dee91077f4ec8f70e08c16c81053c78ee35f52adcf0119fbfd165` |
| `train/fake/fake_0087.jpg` | 176532 | `c871a041d08b34c3b67e054a3836b684a7e89375e45d606b9b5a58fc0d2c7011` |
| `train/fake/fake_0088.jpg` | 149092 | `de5358668d57684fae39e480b5a12e5343e34f5eff79308bc02177d2c17b8ab2` |
| `train/fake/fake_0089.jpg` | 96784 | `71cd7b310c931c64d98557081d8e147113553bc09ab68a916c95cf655d00db38` |
| `train/fake/fake_0090.jpg` | 83853 | `7b7716641d6aab1e8d694f1aa69bfe266632667f319a264a449b731f05c76b92` |
| `train/fake/fake_0091.jpg` | 27307 | `9f2b4ce87de98b0722e1abb10aa2f99ef9593b38f1e432ff7ea66f0f81dd4b84` |
| `train/fake/fake_0092.jpg` | 139243 | `ecf8f398a195c69e80a926875bee6e1a6da95f26edb2258b8e746a011bfc8b13` |
| `train/fake/fake_0093.jpg` | 131870 | `1237ce1ba1ef92531d0c254300b3a262acaa0c8828878ed667a08649196f3109` |
| `train/fake/fake_0094.jpg` | 124776 | `68af1b6eb5ea0cde4c1fc600cd7325160e05aee92f6a83dabe5239aacaafb635` |
| `train/fake/fake_0095.jpg` | 207163 | `48d0c618fb25e51d43eb091b06616bcb665862e5424bb2c8a8ed2932b5110e42` |
| `train/fake/fake_0096.jpg` | 67275 | `9775eef259be570c424f08384f51e3718b2e8ca24d8c720586c815e059cc565f` |
| `train/fake/fake_0097.jpg` | 142447 | `3efb2c624e1ade552b414a0fc1fe507071cee52537e24dc7e022d5c26a414343` |
| `train/fake/fake_0098.jpg` | 250689 | `97379fa4c409ef383e2fc7b44b85e8a3452f89c96a49e8fb36603cfd648d36bf` |
| `train/fake/fake_0099.jpg` | 67572 | `b784920ec117e76dde02f9d91880a01bfd8dfab62a9e24a2297f3488e2761688` |
| `test/real/real_0000.jpg` | 23544 | `bd76d02b7650f1908eab14da1378171293c0cfda755499300c4902abfd9fef01` |
| `test/real/real_0001.jpg` | 33496 | `77f1752ed263c8676170d29ebde3e3c53747ae72b132d47ea726fd76ba0454de` |
| `test/real/real_0002.jpg` | 66684 | `c279b83de5e0d24d1c2d4ea6f182c692086dce34a394fecde1d11a652a03cb66` |
| `test/real/real_0003.jpg` | 58239 | `0a3150862101c0c61f135f73134f6d2e1d1fd08c1c95bb749577f6eb927a673f` |
| `test/real/real_0004.jpg` | 52725 | `e010aa40fddf0ebff67fed0fe06bce636bd8563f856e0fee86581c9cadbe58b2` |
| `test/real/real_0005.jpg` | 53564 | `9bf75ece3dc9e72d36ab8dfc94216e8073a10c1f524bcd790bd433959c1ed0ec` |
| `test/real/real_0006.jpg` | 50120 | `26c8439cc5923c11aa03e83c813752d4100ec17ca6f4634c0b1eab8be4964661` |
| `test/real/real_0007.jpg` | 54434 | `41fd1df1fb615f9b21e0340b27bf4f98f2b3bd212e14533ae3584f2c9bc9ee49` |
| `test/real/real_0008.jpg` | 22852 | `29bc28a5767520f448e071db284a0c51df91d36714b0dd83c9aa7ba9a17860cc` |
| `test/real/real_0009.jpg` | 62940 | `116c9eef0efa3ca9c2bbb56c5fa77e8a2c29368a177d166e6c56c90bfeaf3a37` |
| `test/real/real_0010.jpg` | 47025 | `669cffbd551c7d55304fd4e6e76706301da96b34fdcde8eee4542f6354bab78c` |
| `test/real/real_0011.jpg` | 40892 | `7182f13b3d5e442389b87f26308d194e6d595c5f99125f5088e58d408ad7fcae` |
| `test/real/real_0012.jpg` | 44576 | `e485b6ed0efea768aa71a622421c22188653958352aef4f3b963358671e6a3bf` |
| `test/real/real_0013.jpg` | 69890 | `6f99fb48896ff24dad8cafaa583949df0538cdd382df14e979f167f1cc679b0b` |
| `test/real/real_0014.jpg` | 64785 | `d907adc7cad8ea43733059110c2ca9521687a9bb055daa5aa2eb5e6b9cab805b` |
| `test/real/real_0015.jpg` | 51002 | `d59858c4858bd7d8eb74b25ca4a74db46bcd1fee9a64d48caf729c9eec1cd217` |
| `test/real/real_0016.jpg` | 31218 | `0cab6d134df064e8011766c5ec24f4c78918b2aa9b6986232f9197f95fd62aee` |
| `test/real/real_0017.jpg` | 35779 | `c1916f0d3149851ae1838d507aa799d92003d8f1d0b69df9e6857a5dec420c2a` |
| `test/real/real_0018.jpg` | 39660 | `944f2f3624e65c903c9e59e21ad6b40ed91fbd306fa6118d65265da66a0f8c36` |
| `test/real/real_0019.jpg` | 75409 | `e003e2de7430d5adc563990c4b397bec01823951951185e77c9627f3be3cd1fa` |
| `test/fake/fake_0000.jpg` | 168325 | `099b309055f4693616edcec0858fa6624be47a871349978071434a31de507d8f` |
| `test/fake/fake_0001.jpg` | 113197 | `8dbda693df07a04ace66eb0abe88187477fe22a8f2521527b8cc11971f9644a6` |
| `test/fake/fake_0002.jpg` | 148301 | `d445a7b5f7aa0787db0e27eaaa650b09a06844cf751877a8c754ec325e6cc867` |
| `test/fake/fake_0003.jpg` | 186053 | `c0789f99bfb8c51740d9968df0a7f3e16d918ecad66dfda9e32529f7d3d2607a` |
| `test/fake/fake_0004.jpg` | 206258 | `f8b519d6b544d2a780f6dcc1a38eb389a945c72b5666d2c90ab579538d7faffc` |
| `test/fake/fake_0005.jpg` | 113252 | `5416e1bca45f39a50bd692eb53cd76dc0b7b645cdbf28cbd63479ac8a197d502` |
| `test/fake/fake_0006.jpg` | 144510 | `6ec1daead7828463178aa54a6b0f9eaa17cfce41a9a0cc4b53c4379e583cb47e` |
| `test/fake/fake_0007.jpg` | 102396 | `7650cb10a845e83c14a2e0b53d29d5262d044f5464fc93d0afc06c1c63e5d43d` |
| `test/fake/fake_0008.jpg` | 59149 | `94e202f295a7dac76162f4634fb585d8744f0b26a5de17a405c13b46c744c7f2` |
| `test/fake/fake_0009.jpg` | 219731 | `9c410b48b29d4c90a36a3e201bcf0a4ba7597b35d95f98a138cd660d22e45691` |
| `test/fake/fake_0010.jpg` | 172125 | `71216f689a33254df9d31e46048a91ba9a345d873de498076c9eb5234852ed8c` |
| `test/fake/fake_0011.jpg` | 106328 | `8ac30620157795b89495302c6389c3b47e63cde796870a7142b3869520daa541` |
| `test/fake/fake_0012.jpg` | 122991 | `65c4ded984e5ab95d997ffc6f7c53d96ecffc2a88e9d0196fc5e39e81db99d16` |
| `test/fake/fake_0013.jpg` | 99631 | `ecb5f915081de68817a4f2d88bf4f0beaf518afc4a808414d2d762aec7ebc804` |
| `test/fake/fake_0014.jpg` | 315428 | `f2236d773c403aa6303c3dad96734550093ee529060d4788454cff8b4ea5fdfe` |
| `test/fake/fake_0015.jpg` | 118274 | `68cdc4300fb33b60f581cc782d992e04f2d72966d5abc61284a7594ac9f5e1c1` |
| `test/fake/fake_0016.jpg` | 244894 | `b1b142036737d4c63e274cc66c3f05570dbd2aa3b83f346a3b19f2ad9818c45b` |
| `test/fake/fake_0017.jpg` | 181253 | `730b126bd88ed9ed724787a3470c5c0c3e260e01d4b75248cedd0b3638ed9248` |
| `test/fake/fake_0018.jpg` | 109729 | `c6a7de044c9888054ec62e0903a7827be977dc1601e96fd71ea246e5add03128` |
| `test/fake/fake_0019.jpg` | 77979 | `5f0386f7becc9ad203e4e5cfcf61a2fd50794e06ae4bee8f71ec8834093191d3` |
