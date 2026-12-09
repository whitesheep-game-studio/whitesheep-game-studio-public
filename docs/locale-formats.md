# Locale format support

2026-12-08에 README에서 옮긴 문서다.

- Supported locales: exactly `ko`, `ja`, `en`, explicit base and fallback; both must exist.
- ARB: duplicate JSON keys, locale, full matching keys, metadata/placeholder consistency;
  recursive named/simple ICU, plural, select and selectordinal parsing with `other`.
  Date/number skeletons and ICU apostrophe escaping fail explicitly until covered by a dedicated adapter.
- Godot CSV: `keys,ko,ja,en` header (column order may vary), strict rows, duplicate/missing keys,
  nonempty values and named `{placeholders}`.
- PO: Language metadata, duplicate entries, matching keys and named placeholders;
  fuzzy/context/plural entries require an adapter and fail explicitly.
- Web: per-locale strict JSON dictionaries exported from actual source before validation.
  JavaScript source is **not** regex-parsed or executed by the generic parser. The website needs
  its own tested exporter and a reviewed missing-key migration. Keep its Korean legal fallback.

These are structural checks; they do not review translation wording or rewrite fallback policy.
WSDS (`design-system`) remains the owner of common glossary and i18n policy.
