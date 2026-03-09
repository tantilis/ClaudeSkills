# Architectural Patterns (v3.7)

Reusable patterns for preventing common errors in .NET 9 / Blazor WASM / Clean Architecture projects.

## blazor-visibility

Fields referenced in Blazor markup (.razor) must be `protected` or `public`, not `private`.

**Rule**: Any field, property, or method used in a .razor file's markup section must be at least `protected`.

**Wrong**:
```csharp
private bool _isLoading = true;  // Used in @if(_isLoading) — will fail
```

**Right**:
```csharp
protected bool IsLoading { get; set; } = true;  // Accessible from markup
```

**Why**: Blazor compiles .razor to a partial class. Markup becomes a separate file that cannot access private members of the code-behind.

## api-contracts

All API responses use the `Envelope<T>` pattern. Client code must use `.IsSuccessStatusCode`, `.Payload`, and `.ApiErrorResponse`.

**Rule**: Never access raw response body. Always deserialize into `Envelope<T>` and check status.

**Client pattern**:
```csharp
var response = await _httpClient.GetAsync("api/tasks");
var envelope = await response.Content.ReadFromJsonAsync<Envelope<List<TaskDto>>>();
if (envelope.IsSuccessStatusCode)
    return envelope.Payload;
else
    throw new ApiException(envelope.ApiErrorResponse);
```

**Why**: Raw JSON access breaks when response format changes. Envelope provides consistent error handling.

## razor-syntax

Use `@(...)` for typed attribute values in Razor/Blazor markup.

**Rule**: When passing C# expressions as component attribute values, wrap in `@(...)`.

**Wrong**:
```razor
<MudDatePicker Date=_selectedDate DateChanged=OnDateChanged />
```

**Right**:
```razor
<MudDatePicker Date="@(_selectedDate)" DateChanged="@(OnDateChanged)" />
```

**Why**: Without `@()`, the Razor parser may interpret the value as a string literal instead of a C# expression.

## mudblazor-bindings

MudBlazor DatePicker requires `DateTime?` (nullable). Never use dual binding (`@bind-Date` + `DateChanged` simultaneously).

**Rule**: Use either `@bind-Date` OR `Date` + `DateChanged`, never both. DatePicker's Date type is always `DateTime?`.

**Wrong**:
```razor
<MudDatePicker @bind-Date="_date" DateChanged="@OnDateChanged" />
```

**Right**:
```razor
<MudDatePicker Date="@(_date)" DateChanged="@(async (DateTime? d) => { _date = d; await OnDateChanged(); })" />
```

**Why**: Dual binding creates conflicting update paths. The component fires both, causing double-updates or lost state.

## entity-ownership

Place `UserId` / ownership fields at the aggregate root only, not on every child entity.

**Rule**: If `Week` owns `Day` owns `Task`, only `Week` has `UserId`. Query via `Week.UserId`, not `Task.UserId`.

**Wrong**:
```csharp
public class Task { public string UserId { get; set; } }
public class Day { public string UserId { get; set; } }
public class Week { public string UserId { get; set; } }
```

**Right**:
```csharp
public class Task { public Guid DayId { get; set; } }
public class Day { public Guid WeekId { get; set; } }
public class Week { public string UserId { get; set; } }  // Only here
```

**Why**: Duplicated ownership creates sync issues and makes authorization checks inconsistent.

## handler-dependencies

CQRS handler constructors must match actual registered services. Do not inject services that don't exist.

**Rule**: Before writing a handler, check what services are registered in DI. Only inject those.

**Common mistake**: Injecting `ICurrentUserService` when only `IUserContextService` is registered.

**Verification**: Run `dotnet build` after each handler to catch missing DI registrations immediately.

## dto-properties

Use actual DTO property names from the defined contracts, not guessed names.

**Rule**: If `TaskDto` has `Title`, `DueDate`, `Status` — use those exact names. Don't use `Name`, `Deadline`, `State`.

**Verification**: Check the DTO class definition before writing any code that creates or reads DTOs.

**Why**: Property name mismatches cause silent null values in deserialized objects, leading to runtime bugs that are hard to trace.

## type-ambiguity

When multiple types share the same short name (e.g., `Task` from System.Threading.Tasks and domain), add explicit `using` aliases.

**Rule**: Add aliases at the top of files with ambiguous types.

```csharp
using DomainTask = MyApp.Domain.Entities.PlannerTask;
using SystemTask = System.Threading.Tasks.Task;
```

**Why**: Without aliases, the compiler picks the wrong `Task`, causing confusing errors or silent behavioral bugs.
