package ci

import (
	digest "crypto/sha256"
	"encoding/hex"
	"encoding/toml"
	"strings"
)

// ETHOS's repository paradigm admits a shell program in a CI step only when this record names it
// by Forge file, job and the SHA-256 of its parsed step text. Each digest is computed from the
// string the peer projects, so the record cannot drift from the step it admits.
#RetainedSteps: strings.TrimSuffix(toml.Marshal({step: _retainedSteps}), "\n")

_ethosPrerequisiteRetention: {
	class: "operating-system-glue"
	owner: "#EthosRelease.#linuxProvide in .config/ci/graph/proof.cue"
	reason: "ETHOS's Linux release needs " + strings.Join(#EthosRelease.linuxPackages, ", ") +
		" beside its bundled runtime. On an image without package lists apt cannot install a " +
		"missing package without first refreshing every source, so the step asks dpkg and " +
		"refreshes and installs only what is missing."
	platforms: ["linux"]
	evidence: "GitHub job 150557896799 (ubuntu-24.04 20261129.29.1) failed at a full refresh on " +
		"packages.microsoft.com, a source the job does not use, and job 150505380525 on the same " +
		"image found all three installed; GitLab job 99203 (Mise Debian 13 image, arm64) installed " +
		"only openssh-client; tests/forge/workflows/test_ethos_prerequisites.py runs both " +
		"projections under each peer's shell options."
}

_retainedSteps: [
	_ethosPrerequisiteRetention & {
		file:   ".github/workflows/verify.yml"
		jobs:   ["commit-admission"]
		sha256: hex.Encode(digest.Sum256(_githubEthosPrerequisites))
	},
	_ethosPrerequisiteRetention & {
		file:   ".gitlab-ci.yml"
		jobs:   ["commit-admission", "commit-admission-accepted"]
		sha256: hex.Encode(digest.Sum256(_gitlabEthosPrerequisites))
	},
]
