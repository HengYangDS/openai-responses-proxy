package ci

#Conditions: {
	productProof:             "(github.event_name == 'pull_request' && github.base_ref == 'dev') || (github.event_name == 'push' && github.ref == 'refs/heads/dev')"
	tagPush:                  "github.event_name == 'push' && github.ref_type == 'tag'"
	nativeProof:              #Conditions.productProof + " || (" + #Conditions.tagPush + ")"
	productSHA:               "${{ github.event.pull_request.head.sha || github.sha }}"
	publishedReleaseProof:    "github.event_name == 'release' || github.event_name == 'workflow_dispatch'"
	publishedReleaseTag:      "${{ github.event.release.tag_name || inputs.release_tag }}"
	publishedReleaseCheckout: "${{ github.event_name == 'release' && github.event.release.tag_name || github.sha }}"
}

#CommitEvent: {
	OPENAI_RESPONSES_PROXY_COMMIT_BASE:   "${{ github.ref_type == 'tag' && github.sha || github.event.pull_request.base.sha || github.event.before }}"
	OPENAI_RESPONSES_PROXY_COMMIT_HEAD:   #Conditions.productSHA
	OPENAI_RESPONSES_PROXY_COMMIT_TARGET: "${{ github.event_name == 'pull_request' && format('refs/heads/{0}', github.base_ref) || github.ref }}"
	OPENAI_RESPONSES_PROXY_COMMIT_PEER:   "github"
}
#UvSetup: {
	uses: #Toolchains.githubActions.uv
	with: {
		"cache-suffix": "${{ github.job }}-${{ strategy.job-index }}"
		"version-file": ".config/mise/uv.toml"
	}
}

githubVerify: {
	name: "Verify"
	on: {
		workflow_call: secrets: CODEX_RESPONSES_PROXY_RELEASE_ASSET_SIGNING_KEY: required: false
		push: tags:     ["v*"]
		release: types: ["published"]
		workflow_dispatch: inputs: release_tag: {
			description: "Published vMAJOR.MINOR.PATCH tag to verify"
			required:    true
			type:        "string"
		}
	}
	permissions: contents: "read"
	env: {
		GIT_CONFIG_COUNT:   "1"
		GIT_CONFIG_KEY_0:   "init.defaultBranch"
		GIT_CONFIG_VALUE_0: "main"
	}
	concurrency: {
		group:                "verify-${{ github.workflow }}-${{ github.ref }}"
		"cancel-in-progress": true
	}
	_jobs: {
		"python-matrix":                   _sourceJobs."python-matrix"
		"source-and-governance":           _sourceJobs."source-and-governance"
		"commit-admission":                _sourceJobs."commit-admission"
		python:                            _sourceJobs.python
		"accepted-source":                 _sourceJobs."accepted-source"
		promotion:                         _sourceJobs.promotion
		"tag-metadata":                    _releaseJobs."tag-metadata"
		"python-quality":                  _sourceJobs."python-quality"
		performance:                       _sourceJobs.performance
		"repository-proof":                _sourceJobs."repository-proof"
		"native-assets":                   _nativeJobs."native-assets"
		"native-linux":                    _nativeJobs."native-linux"
		"native-linux-lifecycle":          _nativeJobs."native-linux-lifecycle"
		"release-compatibility":           _releaseJobs."release-compatibility"
		"release-assets":                  _releaseJobs."release-assets"
		"published-release-compatibility": _releaseJobs."published-release-compatibility"
		"branch-proof":                    _admissionJobs."branch-proof"
	}
	jobs: {
		for id, job in _jobs {
			"\(id)": job & {
				if id != "commit-admission" {
					env: #RepositoryUvEnvironment
				}
			}
		}
	}
}
