# Changelog

## [0.1.4](https://github.com/MementoRC/hb-state-store/compare/v0.1.3...v0.1.4) (2026-12-05)


### Bug Fixes

* **ci:** tag the development parent of the promotion merge ([4487e1c](https://github.com/MementoRC/hb-state-store/commit/4487e1cb5101fc36436a08da62248c9c3c7b65a0))
* **ci:** tag the development parent of the promotion merge ([e0c26aa](https://github.com/MementoRC/hb-state-store/commit/e0c26aa2058fe1401f7acd705a41c0c76f77a162))

## [0.1.3](https://github.com/MementoRC/hb-state-store/compare/v0.1.2...v0.1.3) (2026-12-03)


### Bug Fixes

* poison :memory: store instead of resetting on failed rollback ([#25](https://github.com/MementoRC/hb-state-store/issues/25)) ([0961ea0](https://github.com/MementoRC/hb-state-store/commit/0961ea041c483f2d764dc6f4363de5c1b305902f))

## [0.1.2](https://github.com/MementoRC/hb-state-store/compare/v0.1.1...v0.1.2) (2026-12-01)


### Bug Fixes

* harden sqlite store from promotion review ([#21](https://github.com/MementoRC/hb-state-store/issues/21)) ([f935ce0](https://github.com/MementoRC/hb-state-store/commit/f935ce0db0da6abbddfc1fd3254e1a1aabf9d68e))
* read-only StateStoreViews members; sqlite connect timeout ([#22](https://github.com/MementoRC/hb-state-store/issues/22)) ([ae82707](https://github.com/MementoRC/hb-state-store/commit/ae8270798a6fd8574ed5418e0107f2bff1c3c379))

## [0.1.1](https://github.com/MementoRC/hb-state-store/compare/v0.1.0...v0.1.1) (2026-11-30)


### Features

* add LinkedGroupStateAdapter combining records and HWM ([#13](https://github.com/MementoRC/hb-state-store/issues/13)) ([0ac3d68](https://github.com/MementoRC/hb-state-store/commit/0ac3d68a2811d4d812121eacdcd97921c000a4e7))


### Bug Fixes

* only reset connection when ROLLBACK fails inside an open transaction ([#16](https://github.com/MementoRC/hb-state-store/issues/16)) ([5803ebf](https://github.com/MementoRC/hb-state-store/commit/5803ebfeca44411b958d470fa1c1f55491eab3da)), closes [#10](https://github.com/MementoRC/hb-state-store/issues/10)

## 0.1.0 (2026-11-26)


### Features

* implement state_store v0.1 (closes [#1](https://github.com/MementoRC/hb-state-store/issues/1)) ([866fc9f](https://github.com/MementoRC/hb-state-store/commit/866fc9ff0dbdef79e54d988bb397316fbc2d4930))
* state_store v0.1 (durable counters + record store, stdlib-only) ([3137cc5](https://github.com/MementoRC/hb-state-store/commit/3137cc537dd7dca3e448ed13498ea0f3f7b168c9))


### Bug Fixes

* address sourcery review (counter ceiling, :memory: durable, rollback reset, fork, 0600, str names) ([cd60893](https://github.com/MementoRC/hb-state-store/commit/cd6089329f86102c1a395ebdb187f908db40e594))
