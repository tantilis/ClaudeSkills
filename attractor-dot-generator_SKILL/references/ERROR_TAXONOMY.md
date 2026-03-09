# Error Taxonomy (v3.6)

14 error categories observed across attractor pipeline runs. Each category includes the symptom, root cause, and prevention rule.

## 1. Route Mismatch (404)

**Symptom**: API calls return 404; feature appears broken.
**Cause**: Controller route naming doesn't match client URL (e.g., PascalCase vs kebab-case).
**Prevention**: Enforce single route naming convention (kebab-case). Test every endpoint URL in integration tests.

## 2. Missing DI Registration

**Symptom**: `InvalidOperationException: Unable to resolve service for type 'IXxxService'`.
**Cause**: Service not registered in `Program.cs` or `AddXxxFeatures()`.
**Prevention**: Run `dotnet build` after each handler. Check DI registrations match constructor params.

## 3. DTO Property Mismatch

**Symptom**: Deserialized objects have null/default values for some properties.
**Cause**: Property names in code don't match DTO definitions (e.g., `Name` vs `Title`).
**Prevention**: Always reference actual DTO class before writing mapping code.

## 4. Nullable Reference Mismatch

**Symptom**: `CS8600`/`CS8602` warnings; potential NRE at runtime.
**Cause**: Non-nullable type used where null is possible (e.g., `DateTime` vs `DateTime?` for optional dates).
**Prevention**: Match nullability to domain model. DatePicker always uses `DateTime?`.

## 5. Blazor Visibility Error

**Symptom**: `CS0122: inaccessible due to its protection level` in generated Razor code.
**Cause**: Private field/method used in .razor markup.
**Prevention**: All markup-referenced members must be `protected` or `public`.

## 6. Duplicate Key / Migration Conflict

**Symptom**: `SqlException: Violation of PRIMARY KEY constraint` or migration fails.
**Cause**: Entity configurations conflict or migration was not created cleanly.
**Prevention**: One migration per phase. Test with `dotnet ef database update` immediately.

## 7. Infinite Gate Loop

**Symptom**: Pipeline never completes; same nodes execute repeatedly.
**Cause**: Gate condition never becomes true (missing `condition` attribute or wrong field names).
**Prevention**: Every gate must have explicit `condition` referencing actual node IDs. Test with one pass.

## 8. Stub / Placeholder Code

**Symptom**: Feature shows "coming soon" or throws `NotImplementedException`.
**Cause**: Code generation left placeholders instead of implementations.
**Prevention**: No stub code allowed. Every endpoint must be functional. Verify in integration tests.

## 9. State Management Conflict

**Symptom**: UI state doesn't update, or updates twice.
**Cause**: Using `CascadingValue` for mutable state, or dual-binding.
**Prevention**: Use `AppState` service for mutable state. Never combine `@bind-X` with `XChanged`.

## 10. Missing Envelope Wrapper

**Symptom**: Client crashes when API returns error instead of expected data.
**Cause**: Response not wrapped in `Envelope<T>`, or client doesn't check `IsSuccessStatusCode`.
**Prevention**: All controllers return `Envelope<T>`. All clients check status before accessing payload.

## 11. Test Infrastructure Gap

**Symptom**: Tests fail with connection errors or missing services.
**Cause**: `WebApplicationFactory` not configured, or test DB not set up.
**Prevention**: Phase 0 must include test infrastructure. Verify `dotnet test` works before any test phase.

## 12. Type Ambiguity

**Symptom**: `CS0104: ambiguous reference between 'X' and 'Y'`.
**Cause**: Multiple types with same short name in scope (common: `Task`).
**Prevention**: Add `using` aliases for all ambiguous types. Check after each file creation.

## 13. Orphaned Code

**Symptom**: Dead code, unused variables, unreachable branches.
**Cause**: Refactoring left behind old implementations.
**Prevention**: Run component audit after each phase. Remove unused code immediately.

## 14. Configuration Leakage

**Symptom**: Tests modify production config, or dev settings leak to production.
**Cause**: Using `appsettings.json` instead of environment-specific files.
**Prevention**: Strict environment separation. Tests use `appsettings.Testing.json`. Verify config source in Phase 0.
