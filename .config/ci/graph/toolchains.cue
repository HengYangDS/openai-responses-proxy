package ci

import "strings"

// One supply contract selects immutable executors for each peer adapter.
#Toolchains: {
	githubActions: {
		checkout: "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"          // v7.0.1
		python:   "actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0"      // v7.1.0
		uv:       "astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951"        // v10.4.2
		mise:     "jdx/mise-action@c722c743dbd892aaee8cd40b27c07c71f159aa28"           // v5.7.0
		upload:   "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"   // v7.0.2
		download: "actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333" // v8.0.2
	}
	// GitHub's mise-action installs this release.
	miseVersion: "2026.12.17"
	// Every Mise job enables only the tools it runs. The Python compatibility job needs Python and uv;
	// quality adds the repository's other tools; commit admission needs only the pinned ETHOS release.
	compatibility: "python,uv"
	quality:       "\(compatibility),node,npm,cue,aqua:tamasfe/taplo,github:gitleaks/gitleaks,github:rhysd/actionlint,aqua:koalaman/shellcheck,github:lycheeverse/lychee"
	ethos:         "github:HengYangDS/ethos"
	// The repository proof enables every quality tool and ETHOS. Its whitespace-separated form is
	// the mise-action install selection, so the action cache keys this installed set apart.
	proof:     "\(quality),\(ethos)"
	proofArgs: strings.Join(strings.Split("\(quality),\(ethos)", ","), " ")
}

// Local Nox and hosted CI consume text projections of this one release runtime. The image reference is its only
// literal, so one dependency proposal moves the Python patch and the image digest together.
#ReleaseRuntime: {
	linuxImage: "python:3.14.11-bookworm@sha256:e49d39abd1c4bea92dcd5ef3fc2d7af4428bddae392507ab0e9fcca47dbe50d4"
	python:     strings.TrimSuffix(strings.TrimPrefix(strings.SplitN(linuxImage, "@", 2)[0], "python:"), "-bookworm")
}
