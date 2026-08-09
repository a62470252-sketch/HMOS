# Reviewed base-config candidates

Status: **STABILIZATION / RELEASE BLOCKED / VALIDATE-CONFIG-ONLY**.

The two base JSON candidates preserve the deterministic renderer and card-layout
keys found in the superseded local candidate, but they do not make those values
current product authority. They are reviewed configuration evidence for the
canonical generator source at commit `9e5087c`.

Sanitization applied:

- the machine-specific repository root was replaced by the canonical relative
  repository relationship;
- legacy size-variant sources were removed and the list is explicitly empty;
- the accepted production canvas is enforced;
- product-specific format overrides are empty;
- no product-data source was read or copied;
- no seller article, marketplace article, barcode, product identifier,
  credential, machine path, or external path is present;
- all template references remain relative and are checked against files in the
  canonical source/reference tree.

Known gap: the inherited physical-front and visual tuning values are deterministic
renderer defaults only. In particular, the physical-front values are not an
all-SKU geometry authority. Production execution remains prohibited until
geometry authority, visual QA, and a later release decision are accepted.
The base repository relationship is defined for the default ignored `.runtime`
directory. A custom external runtime root requires an untracked local project
overlay that supplies its own repository root.

The canonical placeholder-only example already exists at
`config/examples/product_data.example.json`; a second duplicate example was not
created. Real product data remains local and untracked.
