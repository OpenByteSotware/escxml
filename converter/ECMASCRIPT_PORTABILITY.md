# ECMAScript portability and limits (Stage 96)

## Portable IR lowered now

- Scalar integer/boolean arithmetic and comparisons; `===` and `!==` only when both operands are representable in the restricted scalar model.
- Simple script statements: assignment, `+=`, `-=`, `*=`, `%=`, prefix/postfix `++` and `--`.
- Ordered assignments become language-neutral executable nodes; expression trees are exported as `expression_ir`.
- C90 output uses fixed `long data[]` storage, no heap, and no runtime script interpreter.

## Not lowered: explicit diagnostic ESCX1296

- Dynamic evaluation (`eval`), dynamic code loading, user-defined functions, closures, classes, prototypes, and module imports.
- Object/array mutation, property access, strings, regular expressions, dynamic types, exceptions, loops, async functions, and arbitrary library calls.
- Complex control flow and source-language side effects.

These are **not impossible to implement in C, Go, or Python**. Full ECMAScript behavior needs a compatible runtime, object model, coercion rules, exceptions, GC or explicit memory management, and host APIs. Translating syntax alone does not preserve observable ECMAScript semantics. Some dynamic host functions require an external platform adapter. The converter rejects unimplemented behavior rather than claiming parity.

## Known semantic boundaries

- Only the bounded scalar subset is claimed. C `long` arithmetic differs from ECMAScript Number (IEEE-754 double); overflow, fractions, NaN, infinity, negative zero, and coercion are not equivalent.
- Strict equality is valid for the supported scalar operands only; do not use object or mixed-type comparisons.
- Script splitting is semicolon-based, not a full ECMAScript lexer. Complex syntax must be rejected.
- `var`/`let` with initializer maps to an existing declared SCXML `<data>` variable, not lexical scope creation.
- No W3C IRP test is marked PASS without importing and executing the official test.


## Stage 97 fail-closed lexer boundary

Scalar scripts now reject string/template literals, comments, brackets/braces and mismatched parentheses (`ESCX1297`) before semicolon splitting. These constructs are **not fundamentally untranslatable** into C, Go or Python. They require a typed value model and a complete ECMAScript lexer/parser to preserve semantics. Existing `ESCX1296` diagnostics still cover unsupported control-flow and dynamic behavior. This stage does not claim ECMAScript Number, object or string conformance.


## Stage 98 numeric typing

Generated IR now tags numeric literals as `Number` and ECMAScript datamodel variables as `Number`; generated C uses `double` for this profile. `/` and decimal numeric literals compile as floating-point operations. Existing `escxml-c` remains signed `long`. ECMAScript remainder and Python-style floor division are not emitted as C double expressions. This does not implement ECMAScript numeric coercion, NaN, signed zero, infinities, exact IEEE-754 corner cases, or general typed dynamic values. C targets without IEEE-754 binary64 cannot claim numerical parity.


## Stage 99 Number operations

`/` uses a generated binary64-aware helper for division by zero and NaN; `%` uses C90 `fmod` (truncation-toward-zero, unlike Python `%`). The generated CMake target links `m` on non-MSVC systems. Full ECMAScript Number behavior remains unproven for signaling NaNs, host floating-point traps, mixed-type coercion, precision edge cases, and platforms without binary64. This stage does not claim official W3C IRP PASS.


## Stage 100 typed comparisons

Strict equality (`===`, `!==`) is retained as `Is`/`IsNot` in the language-neutral expression IR. Within the bounded numeric profile, Boolean literals and Boolean comparison results have a distinct static type, and strict Boolean-vs-Number equality is false. Abstract equality coerces Boolean to Number. Variables remain numeric double storage: assigning Boolean values does not retain dynamic type identity. Strings, undefined, null, objects, coercion through ToPrimitive, and arbitrary ECMAScript expressions are not supported.


## Stage 101 tagged values

The C backend adds fixed-storage `ESCX_Value` tags for Number, Boolean, Null and Undefined. Stage 101 generation actively preserves Number and Boolean tags and uses tagged strict/abstract equality for variable-vs-literal comparisons. The parallel `double data[]` field remains as a compatibility/numeric execution view. Null/Undefined constructors and equality helpers exist, but source lowering for those literals and Strings is not yet complete. Objects, arrays, dynamic properties and garbage collection remain unsupported.


## Stage 102 Null, Undefined, and truthiness

`null` and `undefined` are represented by distinct fixed tags. Missing `<data expr>` initializes to Undefined. Strict equality compares tags; abstract equality treats Null and Undefined as equal. `ESCX_ValueToBoolean` implements false for Undefined, Null, false, +0, -0, and NaN; other Numbers and true are true. Stage 102 compiles simple tagged-variable transition conditions directly. General short-circuit expressions that must return an operand rather than a Boolean remain outside the bounded profile. Strings and objects are still unsupported.


## Stage 103 String values

ASCII string literals are represented as tagged immutable values and copied into per-variable fixed C90 buffers. String truthiness is false only for the empty string. Same-type strict and abstract equality compare content. Binary concatenation is supported when a direct operand is a string literal and the other operand is a supported String value. Default capacity is 64 bytes per datamodel variable and is configurable with `ESCX_VALUE_STRING_CAPACITY`; overflow does not truncate. Unicode escape decoding, Number/Boolean-to-String coercion, templates, nested arbitrary concatenation, objects, and mutable string APIs remain unsupported.


## Stage 104 Unicode and UTF-16

String storage and length now use UTF-16 code units. Supplementary characters occupy a high/low surrogate pair, so an emoji contributes two to `string_length`, matching ECMAScript String length behavior. Literal equality compares exact code-unit sequences, with no Unicode normalization. Generated comparison literals are static UTF-16 arrays; initialization literals are validated UTF-8 decoded into fixed UTF-16 buffers. Capacity is measured in UTF-16 code units including one terminator slot. Lone-surrogate source literals, normalization, locale collation, grapheme segmentation, String methods, indexing, and escape-source preservation remain unsupported.


## Stage 105 String length and indexing

`.length` returns the fixed UTF-16 code-unit count. Bracket indexing returns a tagged one-code-unit String, not a Unicode scalar or grapheme. Therefore indexing the two positions occupied by a supplementary character returns the high and low surrogate separately, matching ECMAScript String indexing. Invalid, fractional, negative, NaN, and out-of-range indices produce Undefined. The portable IR records `property` and `index` nodes. Array literals remain rejected. Computed property names, String objects, code-point iteration, methods, and assignment to a string index remain unsupported.


## Stage 106 character methods

`charAt` and `charCodeAt` address UTF-16 code units and truncate ordinary finite fractional indices toward zero. Out-of-range `charAt` returns the empty String; out-of-range `charCodeAt` returns NaN. Single-argument `String.fromCharCode` creates exactly one code unit in destination-owned fixed storage and wraps signed/unsigned values modulo 65536 when the input is representable as C `long`. Values outside the target `long` range fail closed to code unit zero, an explicit low-level portability boundary. Multi-argument `fromCharCode`, `fromCodePoint`, substring/search/case methods, locale behavior, and allocation remain unsupported.


## Stage 107 substring, slice, and substr

One- and two-argument `substring`, `slice`, and `substr` operate on UTF-16 code-unit offsets. Arguments use the existing bounded Number-to-integer path. `substring` clamps into `[0,length]` and swaps reversed endpoints. `slice` interprets negative endpoints relative to length and never swaps. Legacy `substr` interprets its second argument as a length and supports negative start. Output remains fixed-capacity and returns Undefined on destination overflow. General coercion from Strings/objects, infinities beyond the low-level integer boundary, chained receivers, and multi-dimensional temporary values remain unsupported.


## Stage 108 string search methods

`indexOf`, `lastIndexOf`, `includes`, `startsWith`, and `endsWith` search exact UTF-16 code units. Optional positions use the bounded integer/clamping helpers. Empty search strings follow the corresponding bounded position result. Matching is a deterministic naive scan with O(source-length × search-length) worst-case work and O(1) auxiliary storage; it is not part of the state-machine event-loop dispatch path. String/Object coercion, regular expressions, locale collation, normalization, chained receivers, and dynamic search values outside String variables/literals remain unsupported.


## Stage 109 replace and replaceAll

`replace` and `replaceAll` support exact String search values only, not regular expressions. Search and replacement operands are String literals or datamodel String variables. Matching uses UTF-16 code units; replacement strings are copied literally, so `$&`, `$1`, named captures, and replacement callbacks are not interpreted. Empty-search `replace` prepends once; empty-search `replaceAll` inserts at every code-unit boundary. Output overflow returns Undefined without truncation. Because each variable owns one fixed buffer and no hidden scratch storage is allowed, assignments that alias the destination with the receiver, search variable, or replacement variable fail generation with ESCX2099.

### Stage 110 bounded regex replacement

`replace(/pattern/flags,replacement)` supports an allocation-free UTF-16 profile: literals, `.`, `^`, `$`, escapes, `g` and ASCII-only `i`. `$&` expands the whole match. Quantifiers, groups, alternation, character classes, backreferences, lookaround, Unicode properties, callbacks, capture substitutions, and other flags fail generation with ESCX2199.
