# Star edge-coloring for subcubic multigraphs with cactus skeletons

The first construction proves a six-color bound for finite loopless subcubic multigraphs whose underlying simple graph is a cactus. The general target includes other underlying graphs. The [five-color refinement](sharpness/five-colors.md) gives the exact worst-case bound for cactus skeletons. The doubled pentagon has a five-color assignment and a kernel-checked obstruction to four colors. A cactus can have parallel edges in the multigraph. Its simple cycles in the underlying graph are vertex-disjoint by the degree bound.

The [proof](cactus.md) gives a coloring by recursion along the incidence tree of cycles and tree components. The [pseudoforest case](audit.md) supplies the rim coloring and the depth palettes. The [two-cycle case](two-cactus.md) checks the local constraints across a tree or a direct bridge. The Lean modules certify local path conditions for the frozen definitions. The full construction and the incidence-tree argument are proved in the accompanying text.

Use Lean 4.35.0 with Mathlib revision `56a005855ea17e0b0958f73ec801ae140b0a1679`. With the built project's library path in `LEAN_PATH`, run `sh verify-lean.sh` from this directory. To reproduce the independent finite checks, run the following commands from the same directory.

```sh
python3 verify_pseudoforest.py 7
python3 verify_two_cactus.py 12
python3 verify_cactus.py
```

The theorem concerns the exact path and cycle definitions at the pinned admission commit. The proofs and replay files contributed in this directory are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The existing topic files retain their repository license. [Frozen target](https://github.com/lean4human/L4H-20261230-041556-4C87-SixColorStarEdgeColoringOfSubcubicMultigraphs/blob/c28290131c206f0340491b30ab7c6ab26fca14e3/lean/targets/proposition/Target.lean)

Omoomi, Vahid Dastjerdi and Yektaeian cite the known five-color bound for simple subcubic cacti. The present construction allows parallel edges. The six-color multigraph bound under maximum average degree below five halves applies to some subcubic cactus multigraphs. Two triangles with a doubled edge opposite the bridge endpoint on each triangle, joined by one bridge, form a cubic cactus multigraph of maximum average degree three. [Simple cactus theorem](https://arxiv.org/pdf/1911.02343v1#page=4) · [Multigraph survey, Theorem 3.3](https://arxiv.org/pdf/2009.08017v1#page=5)

Bezegová et al. give a five-color theorem for subcubic outerplanar graphs and combine colorings across bridges. Their auxiliary light cacti use a different degree convention and boundary condition. The construction here uses a reserved color on the bridge and disjoint rim palettes at its two endpoints. [Bezegová et al., Theorem 7 and its proof](https://arxiv.org/pdf/1307.1242v1#page=8)

Lužar, Mockovčiaková and Soták allow parallel edges and use a spanning cactus in their seven-color list theorem. Their conditional six-color theorem assumes a matching whose deletion leaves maximum degree at most two and no five-cycle. That matching condition can fail in a cubic cactus multigraph. Join a central vertex by bridges to three triangles, doubling the triangle edge opposite each bridge. A matching that reduces the cubic maximum degree must cover every vertex. Each odd triangle then forces its bridge into the matching, and the three bridges have a common endpoint. [Lužar, Mockovčiaková and Soták, cactus construction and conditional theorem](https://arxiv.org/pdf/1709.03293v1#page=4)

[Detailed prior-work check](prior-work.md)

Run `python3 sharpness/independent.py` for the direct doubled-pentagon replay. To repeat the separate exploratory search, use `cd sharpness && python3 census.py 10`.

The [cycle and theta block extension](theta/audit.md) gives a six-color bound for a wider class. It includes a finite certificate covering theta arms of arbitrary length and an independent closure verifier.
