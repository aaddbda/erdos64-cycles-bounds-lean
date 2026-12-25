import Std

namespace Sharp

theorem split_counts (n h l₀ l₁ l₂ x f m : Nat)
    (hn : n = h + l₀ + l₁ + l₂) (hf : f + l₂ = 2 * h)
    (hx : l₁ + 2 * l₂ = 4 * h + x)
    (hm : 2 * m = 3 * (l₀ + l₁ + l₂) + 4 * h + x) :
    n = 3 * h + f + x + l₀ ∧ l₁ = 2 * f + x ∧ (f + l₀) % 2 = 0 := by
  omega

theorem sharp_gap (n h x f z : Nat) (hn : 32 ≤ n) (he : n = 3 * h + f + x + z)
    (hp : (f + z) % 2 = 0) (hf : 11 ≤ h → 7 ≤ f) (hg : 16 ≤ h → 9 ≤ f)
    (hi : 21 ≤ h → 11 ≤ f)
    (small : ∀ s : Nat, 8 ≤ h → h ≤ 15 → 32 ≤ 3 * h + s → s ≤ 9 →
      (11 ≤ h → 8 ≤ s) → n ≠ 3 * h + s)
    (ten : 8 ≤ h → h ≤ 20 → n ≠ 3 * h + 10) :
    3 * h + 11 ≤ n ∧ (21 ≤ h → 3 * h + 12 ≤ n) := by
  constructor
  · apply Classical.byContradiction
    intro hbad
    by_cases heq : n = 3 * h + 10
    · exact ten (by omega) (by omega) heq
    · exact small (f + x + z) (by omega) (by omega) (by omega)
        (by omega) (by omega) (by omega)
  · omega

theorem edge_bound (n m f h x : Nat) (hn : 32 ≤ n) (hm : 3 ≤ m)
    (hf : f + (m - 3) = 2 * (n - 1))
    (hs : 24 ≤ n - 1 → 12 ≤ f) (hd : 2 * m = 3 * n + h + x) :
    m + 11 ≤ 2 * n ∧ h + x + 22 ≤ n := by
  omega

theorem at_forty_one (h l : Nat) (hn : h + l = 41) (hg : 3 * h + 11 ≤ 41)
    (ht : h ≠ 10) : h ≤ 9 ∧ 32 ≤ l := by
  omega

-- For the split at (41,9,0), a marked path from a midpoint w to x
-- has a middle vertex y. Another marked path uses z and ends at t.
-- The guard prevents either endpoint from being the opposite middle vertex.
theorem guarded_cycle (E : Nat → Nat → Prop) (symm : ∀ u v, E u v → E v u)
    (root : ∀ i, 1 ≤ i → i ≤ 9 → E 0 i)
    (child : ∀ i, 10 ≤ i → i ≤ 27 → E (i / 2 - 4) i)
    (x y w z t : Nat) (hx : 10 ≤ x ∧ x ≤ 27) (ht : 10 ≤ t ∧ t ≤ 27)
    (hw : 10 ≤ w) (hy : 10 ≤ y) (hz : 10 ≤ z) (hd : x / 2 ≠ t / 2)
    (hxy : x ≠ y) (hxw : x ≠ w) (htz : t ≠ z) (htw : t ≠ w)
    (hyw : y ≠ w) (hzw : z ≠ w) (hyz : y ≠ z)
    (a : E w y) (b : E y x) (c : E w z) (d : E z t)
    (guard : (28 ≤ y ∧ 28 ≤ z) ∨ (¬ E w x ∧ ¬ E w t)) :
    let i := x / 2 - 4
    let j := t / 2 - 4
    [0, i, x, y, w, z, t, j].Nodup ∧
    E 0 i ∧ E i x ∧ E x y ∧ E y w ∧ E w z ∧ E z t ∧ E t j ∧ E j 0 := by
  have hxz : x ≠ z := by
    rcases guard with g | g
    · omega
    · intro h
      exact g.1 (h.symm ▸ c)
  have hty : t ≠ y := by
    rcases guard with g | g
    · omega
    · intro h
      exact g.2 (h.symm ▸ a)
  dsimp
  constructor
  · simp [List.nodup_cons]
    omega
  · exact ⟨root _ (by omega) (by omega), child x hx.1 hx.2, symm _ _ b,
      symm _ _ a, c, d, symm _ _ (child t ht.1 ht.2), symm _ _ (root _ (by omega) (by omega))⟩


theorem degree_gap (n h x f z D : Nat) (he : n = 3 * h + f + x + z)
    (hp : (f + z) % 2 = 0) (hd : D ≤ x + 4)
    (ha : 11 ≤ h → 7 ≤ f) (hb : 16 ≤ h → 9 ≤ f) (hc : 21 ≤ h → 11 ≤ f) :
    (11 ≤ h → 3 * h + D + 4 ≤ n) ∧ (16 ≤ h → 3 * h + D + 6 ≤ n) ∧
    (21 ≤ h → 3 * h + D + 8 ≤ n) := by
  omega

theorem cubic_set (n m t e rem : Nat) (ht : t + 24 ≤ n)
    (hd : m + e = rem + 3 * t) (hf : rem + 12 ≤ 2 * (n - t)) :
    m + e + 12 ≤ 2 * n + t ∧ (t ≤ e → m + 12 ≤ 2 * n) := by
  omega


theorem separator_sizes (mu u v n : Nat) (hmu : 28 ≤ mu)
    (hu : mu ≤ u + 1) (hv : mu ≤ v + 1) (hn : u + v + 1 ≤ n) :
    55 ≤ n ∧ (n + 1 ≤ 2 * mu → u + 1 = mu ∧ v + 1 = mu ∧ n = u + v + 1) := by
  omega

theorem bridge_sizes (mu u v n : Nat) (hmu : 28 ≤ mu)
    (hu : mu ≤ u) (hv : mu ≤ v) (hn : u + v ≤ n) :
    56 ≤ n ∧ 2 * mu - 1 < n := by
  omega

end Sharp
