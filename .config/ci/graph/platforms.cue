package ci

import "list"

// Each supported platform once: the release asset that its native builder produces and its runner
// on each Forge that runs it. The peer adapters read their runner selectors here and name none
// themselves.
#Platforms: {
	macos: {
		release: "macos-arm64"
		github:  "macos-latest"
	}
	linux: {
		release: "linux-x86_64"
		github:  "ubuntu-24.04"
	}
}

// The released platform identities, in the product's sorted order.
#ReleasePlatforms: list.SortStrings([for _, platform in #Platforms {platform.release}])

// The Python compatibility job runs natively on this platform.
#CompatibilityPlatform: #Platforms.macos
