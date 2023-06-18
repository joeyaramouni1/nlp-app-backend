# nlp-app-backend

## App Config

- Run:
  `brew install zsh asdf direnv git openssl readline sqlite3 xz zlib libpq librdkafka `
- Add the below to zshrc file:

```bash
# python config
for l in bzip2 libpq librdkafka libzip openblas openssl readline sqlite3 xz zlib; do
   _lib_prefix=$(brew --prefix $l); \
   export LDFLAGS="${LDFLAGS} -L${_lib_prefix}/lib"; \
   export CPPFLAGS="${CPPFLAGS} -I${_lib_prefix}/include"; \
   unset _lib_prefix; \
done;
export CONFIGURE_OPTS="--with-openssl=$(brew --prefix openssl)"

pipx-install-w-python-ver () {
    _python_version=$1
    shift
    _prev_python_version=$(python --version | cut -d" " -f2)
    asdf shell python $_python_version
    python --version
    python -m pip install pipx
    python -m pipx install "$@"
    python -m pip freeze | xargs python -m pip uninstall --yes
    asdf shell python $_prev_python_version
}

#
#   local bin
#    for easy high precedence tools
#
export PATH="$HOME/.local/bin:$PATH"

#
#   asdf - should be last entry in .profile so that it places highest precedence on your PATH
#    `brew install asdf`
#
source "$(brew --prefix asdf)/libexec/asdf.sh"
```

## Updating an Existing Repo

- Update `.drone.yml` based on template
- Add `Makefile` based on template
- Run `poetry init` to create `pyproject.toml`, or copy existing file from the template and change the project and version name
- Add needed dependencies to `pyproject.toml` under `[tool.poetry.dependencies]`
- copy everything from the template from `[tool.poetry.dev-dependencies]` down and add it into the pyproject toml file
- run `poetry lock` to create the lock file
- the `pyproject.toml` should use semantic versioning (semvar) for easy upgrading, e.g. `"pytest" = "^6.2.1"`
- run `make setup`
- If any of the dependencies fail on `poetry install`, add the needed dependency in the `pyproject.toml` file, remove the existing `poetry.lock` file and run `make setup.uninstall` then `make setup` again
- run `make format` to take care of any linting
- push the PR!
