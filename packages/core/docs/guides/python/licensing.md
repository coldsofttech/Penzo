# Licensing

A licence unlocks the add-ons installed on a computer. There is one per computer, shared by every
family on it. Penzo does not install add-ons; see [Add-ons](addons.md) to get them.

```python
import penzo

with penzo.client() as c:
    request = c.license.request("trial")  # or "pro"
    print(request.email, request.message)  # send this to ask for a licence

    c.license.set(token)  # the key, or the text of the licence file
    print(c.license.status())
    c.license.remove()
```

| Method | Returns | Raises |
| --- | --- | --- |
| `status()` | `LicenseInfo` | |
| `plans()` | `dict`: Free `limits`, and `free` and `pro` counts of built-in `content` | |
| `set(token)` | `LicenseInfo` | `NoAddonsError` without add-ons; `LicenseError` if it unlocks none of them |
| `remove()` | `LicenseInfo` | `NoAddonsError` without add-ons |
| `request(type)` | `LicenseRequest` for `"trial"` or `"pro"`; sends nothing | `LicenseError` for another type |

`LicenseInfo.features` lists a `LicensedFeature` for each installed feature, with its `id`, `name`
and whether it is `unlocked`.

The errors are in `penzo.licensing`.

The REST API has the same actions at `GET`, `PUT` and `DELETE /api/v1/license` and
`POST /api/v1/license/request`. Each needs a signed-in family; `PUT` and `DELETE` need its admin.
