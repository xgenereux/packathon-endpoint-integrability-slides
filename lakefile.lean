import Lake

open System Lake DSL

-- A self-contained deck: it depends on VersoSlides only (not on `SpherePacking` or Mathlib).
-- The Lean code on the slides is shown as plain code blocks and is not elaborated.
require «verso-slides» from git "https://github.com/leanprover/verso-slides.git"@"v4.36.0"

package «endpoint-integrability-slides» where
  version := v!"0.1.0"

lean_lib EndpointSlides where
  allowNonModules := true

@[default_target] lean_exe «endpoint-slides» where
  root := `Main
  allowNonModules := true
