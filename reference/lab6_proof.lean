theorem filterRule (P Q : Prop) : P ∧ Q → Q ∧ P := by
  intro h
  constructor
  · exact h.2
  · exact h.1

def ordered : List Nat → Prop
  | [] => True
  | [_] => True
  | a :: b :: rest => a ≤ b ∧ ordered (b :: rest)

def badSort (_xs : List Nat) : List Nat := []

theorem badSortOrdered (xs : List Nat) : ordered (badSort xs) := by
  simp [ordered, badSort]

def sortSpec (xs ys : List Nat) : Prop :=
  ordered ys ∧ xs.Perm ys

theorem badSortFails : ¬ sortSpec [1] (badSort [1]) := by
  intro h
  have equalLength := h.2.length_eq
  simp [badSort] at equalLength

def keep (p : Nat → Bool) : List Nat → List Nat
  | [] => []
  | x :: xs => if p x then x :: keep p xs else keep p xs

theorem keepLength (p : Nat → Bool) (xs : List Nat) :
    (keep p xs).length ≤ xs.length := by
  induction xs with
  | nil => simp [keep]
  | cons x xs ih =>
    cases h : p x <;> simp [keep, h] <;> omega

#print axioms filterRule
#print axioms badSortOrdered
#print axioms badSortFails
#print axioms keepLength
