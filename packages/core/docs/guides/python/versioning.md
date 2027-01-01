# Versions and compatibility

`penzo` follows [Semantic Versioning](https://semver.org/).

## What is public

- The names `penzo` and its subpackages export, such as `penzo.Money` or
  `penzo.categories.Category`.
- The documented methods and fields of the objects they return, such as `client.families.list()`.

Anything whose name, or whose module's name, starts with an underscore is private and can change in
any release. Import from a package, not from a module inside it.

## What a version number tells you

| Release | Before 1.0 | From 1.0 |
| --- | --- | --- |
| Can break your code | A new minor version (0.2 to 0.3) | A new major version (1.x to 2.0) |
| Adds without breaking | A new patch or minor version | A new minor version |
| Fixes only | A new patch version | A new patch version |

A breaking change is one that can stop working code from working: removing or renaming a public
name, adding a required argument, or changing what is accepted, returned or raised. Each one is
listed in the [changelog](../../../../../CHANGELOG.md).

Before 1.0, pin the minor version, for example `penzo>=0.1,<0.2`.
