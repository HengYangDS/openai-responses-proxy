package ci

import "strings"

// One supply contract selects immutable executors for each peer adapter.
#Toolchains: {
	githubActions: {
		checkout: "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"          // v7.0.1
		python:   "actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0"      // v7.1.0
		uv:       "astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951"        // v10.4.2
		mise:     "jdx/mise-action@138657d3802327733c2c415677eb495ff96a46ca"           // v5.6.0
		upload:   "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"   // v7.0.2
		download: "actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333" // v8.0.2
	}
	// The Debian variant carries the shell that GitLab's Docker executor runs; the scratch default has none.
	gitlabMiseImage: "ghcr.io/jdx/mise:2026.12.5-debian@sha256:4f57f4d41135e71b3e42c2301ef58b0639319d17c1b93cdd9d2252791453df93"
	// GitHub's mise-action installs this release, read from the GitLab image's tag, so both peers run one Mise.
	miseVersion: strings.TrimSuffix(strings.Split(strings.Split(gitlabMiseImage, ":")[1], "@")[0], "-debian")
	// Every Mise job enables only the tools it runs. The Python compatibility job needs Python and uv;
	// quality adds the repository's other tools; commit admission needs only the pinned ETHOS release.
	compatibility: "python,uv"
	quality:       "\(compatibility),node,npm,cue,aqua:tamasfe/taplo,github:gitleaks/gitleaks,github:rhysd/actionlint,aqua:koalaman/shellcheck,github:lycheeverse/lychee"
	ethos:         "github:HengYangDS/ethos"
}

// Local Nox and hosted CI consume text projections of this one release runtime. The image reference is its only
// literal, so one dependency proposal moves the Python patch and the image digest together.
#ReleaseRuntime: {
	linuxImage: "python:3.14.11-bookworm@sha256:79db614891363dab29381bf6fd091cad93450a35e6dc2305465e327d7796bb0d"
	python:     strings.TrimSuffix(strings.TrimPrefix(strings.SplitN(linuxImage, "@", 2)[0], "python:"), "-bookworm")
}
