import Init
/- Model of the table manifest pairing guard. Pair IDs, piece and kind are
   encoded as Nats. Python checks the name suffix and metadata directly.
   This says nothing about audio, scores or the scientific metric. -/
namespace PairCoverage
inductive Mix where
  | own | band | drums
  deriving DecidableEq, Repr
structure Row where
  pair : Nat
  piece : Nat
  kind : Nat
  mix : Mix
  deriving DecidableEq, Repr
def has (target : Row) : List Row → Bool
  | [] => false
  | r :: rest => decide (target = r) || has target rest
theorem has_iff (target : Row) (rows : List Row) : has target rows = true ↔ target ∈ rows := by
  induction rows with
  | nil => simp [has]
  | cons r rest ih => simp [has, ih, List.mem_cons]
def one (rows : List Row) (r : Row) : Bool :=
  has {r with mix := .own} rows && has {r with mix := .band} rows && has {r with mix := .drums} rows
def complete (rows : List Row) : List Row → Bool
  | [] => true
  | r :: rest => one rows r && complete rows rest
theorem complete_member (rows todo : List Row) (h : complete rows todo = true)
    (r : Row) (mem : r ∈ todo) : one rows r = true := by
  induction todo with
  | nil => simp at mem
  | cons a tail ih =>
    simp only [complete, Bool.and_eq_true] at h
    rcases List.mem_cons.mp mem with eq | rest
    · subst eq; exact h.1
    · exact ih h.2 rest
theorem drums_partner (rows : List Row) (h : complete rows rows = true)
    (r : Row) (mem : r ∈ rows) : {r with mix := .drums} ∈ rows := by
  have hr := complete_member rows rows h r mem
  simp only [one, Bool.and_eq_true] at hr
  exact (has_iff _ _).mp hr.2
theorem own_partner (rows : List Row) (h : complete rows rows = true)
    (r : Row) (mem : r ∈ rows) : {r with mix := .own} ∈ rows := by
  have hr := complete_member rows rows h r mem
  simp only [one, Bool.and_eq_true] at hr
  exact (has_iff _ _).mp hr.1.1
theorem band_partner (rows : List Row) (h : complete rows rows = true)
    (r : Row) (mem : r ∈ rows) : {r with mix := .band} ∈ rows := by
  have hr := complete_member rows rows h r mem
  simp only [one, Bool.and_eq_true] at hr
  exact (has_iff _ _).mp hr.1.2
#print axioms band_partner
#print axioms drums_partner
#print axioms own_partner
end PairCoverage
