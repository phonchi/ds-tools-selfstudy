-- Paste this entire file into the Lean browser editor.
theorem filterRule (P Q : Prop) : P ∧ Q → Q ∧ P := by
  intro h
  constructor
  · sorry -- TODO: supply evidence for Q
  · sorry -- TODO: supply evidence for P

def ordered : List Nat → Prop
  | [] => True
  | [_] => True
  | a :: b :: rest => a ≤ b ∧ ordered (b :: rest)

def badSort (_xs : List Nat) : List Nat := []

theorem badSortOrdered (xs : List Nat) : ordered (badSort xs) := by
  simp [ordered, badSort]

-- TODO: replace the existing sortSpec definition below; do not append a duplicate.
-- Insert badSortFails immediately after it. Prove the repaired specification
-- fails for a concrete nonempty input.
def sortSpec (xs ys : List Nat) : Prop :=
  ordered ys

-- Optional challenge: induction.
def keep (p : Nat → Bool) : List Nat → List Nat
  | [] => []
  | x :: xs => if p x then x :: keep p xs else keep p xs

theorem keepLength (p : Nat → Bool) (xs : List Nat) :
    (keep p xs).length ≤ xs.length := by
  sorry -- TODO: induction, split p x, simplify, omega

#print axioms filterRule
#print axioms badSortOrdered
#print axioms keepLength
