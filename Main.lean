import VersoSlides
import EndpointSlides

open VersoSlides

def deckCss : CssFile where
  filename := "custom.css"
  contents := ⟨include_str "custom.css"⟩

public def main : IO UInt32 :=
  slidesMain
    (config := { theme := "white", slideNumber := true, transition := "none", center := false,
                 extraCss := #[deckCss] })
    (doc := %doc EndpointSlides)
