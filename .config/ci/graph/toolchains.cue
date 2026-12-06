package ci

import "strings"

// One supply contract selects immutable executors for each peer adapter.
#Toolchains: {
	githubActions: {
		checkout: "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"          // v7.0.1
		python:   "actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0"      // v7.1.0
		uv:       "astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951"        // v10.4.2
		mise:     "jdx/mise-action@7e2b3c3d1450331892809a84e22e30e3f52c1e92"           // v5.5.0
		upload:   "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"   // v7.0.2
		download: "actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333" // v8.0.2
	}
	// The Debian variant carries the shell that GitLab's Docker executor runs; the scratch default has none.
	gitlabMiseImage: "ghcr.io/jdx/mise:2026.12.3-debian@sha256:4af4af0fdd0545c9bc5a7cde5522501d7745a055d53917e9ed445039d3702096"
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
	linuxImage: "python:3.14.10-bookworm@sha256:13a57226943464d23f343a209504f1c2771d497f23b3306c3eda85ec214ac9ca"
	python:     strings.TrimSuffix(strings.TrimPrefix(strings.SplitN(linuxImage, "@", 2)[0], "python:"), "-bookworm")
}
