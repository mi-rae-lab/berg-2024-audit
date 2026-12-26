module
public import Mathlib.Tactic
public import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
@[expose] public section

namespace Audit
open Finset
noncomputable section
variable {ι : Type} (s : Finset ι)

/-- Unweighted mean on one common finite set. -/
def avg (x : ι → ℝ) : ℝ := (∑ i ∈ s, x i) / s.card

/-- Scaled cross-product. This is n(n−1) times the usual sample covariance for n ≥ 2. -/
def cross (x y : ι → ℝ) : ℝ := (s.card : ℝ) * (∑ i ∈ s, x i * y i)
    - (∑ i ∈ s, x i) * (∑ i ∈ s, y i)

/-- Normalized cross-product. Use as a correlation only for positive marginal sums of squares. -/
def corr (x y : ι → ℝ) := cross s x y / Real.sqrt (cross s x x * cross s y y)

theorem pairedMean (x y : ι → ℝ) : avg s (fun i => x i - y i) = avg s x - avg s y := by
  simp [avg, sum_sub_distrib, sub_div]

theorem centeredCross (x y : ι → ℝ) (hn : 0 < s.card) :
    cross s x y = s.card * ∑ i ∈ s, (x i - avg s x) * (y i - avg s y) := by
  have h : (s.card : ℝ) ≠ 0 := by positivity
  simp_rw [sub_mul, mul_sub, sum_sub_distrib, ← sum_mul, ← mul_sum]
  simp only [sum_const, nsmul_eq_mul, avg, cross]
  field_simp
  ring

theorem crossSubLeft (x y z : ι → ℝ) :
    cross s (fun i => x i - y i) z = cross s x z - cross s y z := by
  simp only [cross, sub_mul, sum_sub_distrib]
  ring

theorem crossSubRight (z x y : ι → ℝ) :
    cross s z (fun i => x i - y i) = cross s z x - cross s z y := by
  simp only [cross, mul_sub, sum_sub_distrib]
  ring

/-- B is baseline, A is all blurred, I is image-guided selection. -/
theorem sharedBaseline (b a g : ι → ℝ) :
    cross s (fun i => b i - a i) (fun i => g i - b i) =
    cross s b g - cross s a g + cross s a b - cross s b b := by
  rw [crossSubLeft, crossSubRight, crossSubRight]
  ring

theorem baselineAlone (b a g : ι → ℝ) (hbg : cross s b g = 0)
    (hag : cross s a g = 0) (hab : cross s a b = 0) (hbb : 0 < cross s b b) :
    cross s (fun i => b i - a i) (fun i => g i - b i) < 0 := by
  rw [sharedBaseline, hbg, hag, hab]
  linarith

/-- A shared baseline error changes the scaled covariance by its negative
    sum of squares if orthogonal to each error-free difference. -/
theorem baselineError (x y e : ι → ℝ) (hxe : cross s x e = 0) (hey : cross s e y = 0) :
    cross s (fun i => x i + e i) (fun i => y i - e i) = cross s x y - cross s e e := by
  rw [crossSubRight]
  simp only [cross, add_mul, sum_add_distrib] at *
  linear_combination hey - hxe

theorem covScale (x y : ι → ℝ) (a b : ℝ) :
    cross s (fun i => a * x i) (fun i => b * y i) = a * b * cross s x y := by
  have term : ∀ i, a * x i * (b * y i) = (a * b) * (x i * y i) := fun i => by ring
  simp_rw [cross, term, ← mul_sum]
  ring

theorem corrScale (x y : ι → ℝ) (a b : ℝ) (hab : 0 < a*b) :
    corr s (fun i => a * x i) (fun i => b * y i) = corr s x y := by
  unfold corr
  rw [covScale, covScale, covScale]
  rw [show a * a * cross s x x * (b * b * cross s y y) =
      (a*b)^2 * (cross s x x * cross s y y) by ring,
      Real.sqrt_mul (sq_nonneg _), Real.sqrt_sq hab.le,
      mul_div_mul_left _ _ hab.ne']

theorem reverseBoth (b a g : ι → ℝ) :
    corr s (fun i => a i - b i) (fun i => b i - g i) =
    corr s (fun i => b i - a i) (fun i => g i - b i) := by
  simpa only [neg_one_mul, neg_sub] using
    corrScale s (fun i => b i - a i) (fun i => g i - b i) (-1) (-1) (by norm_num)

/-- In a balanced design, identical participant terms and equal residual totals
    leave no adjustment to the unweighted difference of means. -/
theorem balancedFit (x y u : ι → ℝ) (α β : ℝ) (hn : 0 < s.card)
    (eq : ∑ i ∈ s, (x i - u i - α) = ∑ i ∈ s, (y i - u i - β)) :
    α - β = avg s x - avg s y := by
  have h : (s.card : ℝ) ≠ 0 := by positivity
  simp only [sum_sub_distrib, sum_const, nsmul_eq_mul] at eq
  unfold avg
  rw [← sub_div, eq_div_iff h]
  linarith

/-- Sufficient condition for those residual totals under a common inverse
    covariance with equal diagonal and equal off-diagonal entries. -/
theorem compoundScore (p q total x y : ℝ) (hp : p ≠ q)
    (hx : p*x + q*(total-x) = 0) (hy : p*y + q*(total-y) = 0) : x = y := by
  have h : (p-q)*(x-y) = 0 := by linear_combination hx - hy
  exact sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_left (sub_ne_zero.mpr hp))

/-- Eleven paired differences represented by exact sums in column order
    sum x, sum y, sum x², sum y², sum xy. -/
def pearson11 (x y xx yy xy : ℝ) : ℝ :=
  (11*xy - x*y) / Real.sqrt ((11*xx - x*x) * (11*yy - y*y))

theorem corrFromSums (x y : ι → ℝ) (h : s.card = 11) :
    corr s x y = pearson11 (∑ i ∈ s, x i) (∑ i ∈ s, y i) (∑ i ∈ s, x i ^ 2)
      (∑ i ∈ s, y i ^ 2) (∑ i ∈ s, x i * y i) := by
  simp [corr, cross, pearson11, h, sq]

/-- Enclose a negative correlation by squaring positive quantities only. -/
theorem negativeBounds {x y xx yy xy l u : ℝ}
    (ha : 0 < 11*xx-x*x) (hb : 0 < 11*yy-y*y) (hc : 11*xy-x*y < 0)
    (hu : 0 < u)
    (hlo : l^2 * ((11*xx-x*x)*(11*yy-y*y)) < (11*xy-x*y)^2)
    (hhi : (11*xy-x*y)^2 < u^2 * ((11*xx-x*x)*(11*yy-y*y))) :
    -u < pearson11 x y xx yy xy ∧ pearson11 x y xx yy xy < -l := by
  have hd := mul_pos ha hb
  have hs := Real.sqrt_pos.2 hd
  rw [← Real.sq_sqrt hd.le, ← mul_pow] at hlo hhi
  unfold pearson11
  rw [lt_div_iff₀ hs, div_lt_iff₀ hs, neg_mul, neg_mul]
  constructor
  · nlinarith [mul_pos hu hs]
  · nlinarith

def bkb : ℝ := pearson11 (-1090) (-195) 116750 8775 18175

theorem bkbBounds : -0.168337 < bkb ∧ bkb < -0.168336 := by
  unfold bkb
  apply negativeBounds <;> norm_num

def srt : ℝ := pearson11 (-274) 0 7524 536 (-472)

theorem srtBounds : -0.771169 < srt ∧ srt < -0.771168 := by
  unfold srt
  apply negativeBounds <;> norm_num

def vowels : ℝ := pearson11 52920 (-1) 273831960 26390279 (-1396531)

theorem vowelsBounds : -0.061766 < vowels ∧ vowels < -0.061765 := by
  unfold vowels
  apply negativeBounds <;> norm_num

def consonants : ℝ := pearson11 45406 (-410) 214284494 11269464 (-7240023)

theorem consonantsBounds : -0.319097 < consonants ∧ consonants < -0.319096 := by
  unfold consonants
  apply negativeBounds <;> norm_num

def easyQSMD : ℝ := pearson11 (-2857) (-433) 2332933 1340603 (-400422)

theorem easyQSMDBounds : -0.353450 < easyQSMD ∧ easyQSMD < -0.353449 := by
  unfold easyQSMD
  apply negativeBounds <;> norm_num

def difficulty : ℝ := pearson11 (-75) (-9) 533 23 48

theorem difficultyBounds : -0.726549 < difficulty ∧ difficulty < -0.726548 := by
  unfold difficulty
  apply negativeBounds <;> norm_num

def quality : ℝ := pearson11 73 0 507 10 0

theorem qualityExact : quality = 0 := by
  norm_num [quality, pearson11]

/-- A full unit of the last printed place covers ordinary rounding and truncation.
    For the raw ratings, nonzero positive common rescalings preserve correlation. -/
theorem allSeven :
    0.01 < |bkb - (-0.76)| ∧
    0.01 < |srt - (-0.80)| ∧
    0.01 < |vowels - (-0.46)| ∧
    0.01 < |consonants - (-0.26)| ∧
    0.01 < |easyQSMD - (-0.45)| ∧
    0.01 < |difficulty - (-0.13)| ∧
    0.01 < |quality - 0.19| := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · rw [lt_abs]
    left
    linarith [(bkbBounds).1, (bkbBounds).2]
  · rw [lt_abs]
    left
    linarith [(srtBounds).1, (srtBounds).2]
  · rw [lt_abs]
    left
    linarith [(vowelsBounds).1, (vowelsBounds).2]
  · rw [lt_abs]
    right
    linarith [(consonantsBounds).1, (consonantsBounds).2]
  · rw [lt_abs]
    left
    linarith [(easyQSMDBounds).1, (easyQSMDBounds).2]
  · rw [lt_abs]
    right
    linarith [(difficultyBounds).1, (difficultyBounds).2]
  · rw [qualityExact]
    norm_num

/-- If an interval is centered on its estimate and nonnegative in half-width,
    even the displayed endpoint order is impossible for these two pairs. -/
theorem displayedWald (estimate half : ℝ) (hh : 0 ≤ half) :
    (|estimate - 6.79| ≤ 0.01 → |estimate + half - 0.53| > 0.01) ∧
    (|estimate - (-6.61)| ≤ 0.01 → |estimate - half - (-2.71)| > 0.01) := by
  constructor
  · intro h
    linarith [(abs_le.mp h).1, le_abs_self (estimate + half - 0.53)]
  · intro h
    linarith [(abs_le.mp h).2, neg_le_abs (estimate - half - (-2.71))]

/-- For a Pearson reference null with n = 11 the density on [0,1] is
    proportional to (1−z²)^(7/2). The normalization cancels in the ratio. -/
def kernel (z : ℝ) := Real.sqrt (1-z^2) ^ 7

def area (a b : ℝ) := ∫ z in a..b, kernel z

def tail11 (r : ℝ) := area |r| 1 / area 0 1

theorem kernelContinuous : Continuous kernel := by
  unfold kernel
  fun_prop

open MeasureTheory

def prim3 (x : ℝ) := x - 3*x^3/3 + 3*x^5/5 - 1*x^7/7

theorem int3 (x : ℝ) :
    (∫ z in x..1, (1-z^2)^3) = prim3 1 - prim3 x := by
  apply intervalIntegral.integral_eq_sub_of_hasDerivAt
  · intro z _
    have h := hasDerivAt_id' z
    have d := (((h.sub (((h.pow 3).const_mul 3).div_const 3)).add (((h.pow 5).const_mul 3).div_const 5)).sub (((h.pow 7).const_mul 1).div_const 7))
    convert d using 1
    · rfl
    norm_num
    ring
  · exact Continuous.intervalIntegrable (by fun_prop) _ _

def prim4 (x : ℝ) := x - 4*x^3/3 + 6*x^5/5 - 4*x^7/7 + 1*x^9/9

theorem int4 (x : ℝ) :
    (∫ z in x..1, (1-z^2)^4) = prim4 1 - prim4 x := by
  apply intervalIntegral.integral_eq_sub_of_hasDerivAt
  · intro z _
    have h := hasDerivAt_id' z
    have d := ((((h.sub (((h.pow 3).const_mul 4).div_const 3)).add (((h.pow 5).const_mul 6).div_const 5)).sub (((h.pow 7).const_mul 4).div_const 7)).add (((h.pow 9).const_mul 1).div_const 9))
    convert d using 1
    · rfl
    norm_num
    ring
  · exact Continuous.intervalIntegrable (by fun_prop) _ _

def prim5 (x : ℝ) := x - 5*x^3/3 + 10*x^5/5 - 10*x^7/7 + 5*x^9/9 - 1*x^11/11

theorem int5 (x : ℝ) :
    (∫ z in x..1, (1-z^2)^5) = prim5 1 - prim5 x := by
  apply intervalIntegral.integral_eq_sub_of_hasDerivAt
  · intro z _
    have h := hasDerivAt_id' z
    have d := (((((h.sub (((h.pow 3).const_mul 5).div_const 3)).add (((h.pow 5).const_mul 10).div_const 5)).sub (((h.pow 7).const_mul 10).div_const 7)).add (((h.pow 9).const_mul 5).div_const 9)).sub (((h.pow 11).const_mul 1).div_const 11))
    convert d using 1
    · rfl
    norm_num
    ring
  · exact Continuous.intervalIntegrable (by fun_prop) _ _


def lower (a q : ℝ) :=
    (3*q^2*(prim4 1 - prim4 a) - (prim5 1 - prim5 a))/(2*q^3)

def upper (a q : ℝ) :=
    ((prim4 1 - prim4 a) + q^2*(prim3 1 - prim3 a))/(2*q)

theorem bracket (a q : ℝ) (ha : 0 ≤ a) (hb : a ≤ 1) (hq : 0 < q) :
    lower a q ≤ area a 1 ∧ area a 1 ≤ upper a q := by
  have h (z : ℝ) (hz : z ∈ Set.Icc a 1) :
      (3*q^2*(1-z^2)^4 - (1-z^2)^5)/(2*q^3) ≤ kernel z ∧
      kernel z ≤ ((1-z^2)^4 + q^2*(1-z^2)^3)/(2*q) := by
    have ht : 0 ≤ 1-z^2 := by nlinarith [hz.1, hz.2]
    unfold kernel
    generalize he : 1-z^2 = t at *
    rw [div_le_iff₀ (by positivity : 0 < 2*q^3), le_div_iff₀ (by positivity : 0 < 2*q)]
    have e : (Real.sqrt t)^2 = t := Real.sq_sqrt ht
    let y := Real.sqrt t
    have hy : 0 ≤ y := Real.sqrt_nonneg t
    change 3*q^2*t^4 - t^5 ≤ y^7*(2*q^3) ∧ y^7*(2*q) ≤ t^4 + q^2*t^3
    generalize hx : y = x at *
    have ex : x^2 = t := by rw [← hx]; exact e
    rw [← ex]
    constructor
    · linarith only [show 0 ≤ x^7 * (x-q)^2 * (x+2*q) by positivity]
    · linarith only [show 0 ≤ x^6 * (x-q)^2 by positivity]
  have i3 : IntervalIntegrable (fun z : ℝ => (1-z^2)^3) volume a 1 :=
    Continuous.intervalIntegrable (by fun_prop) _ _
  have i4 : IntervalIntegrable (fun z : ℝ => (1-z^2)^4) volume a 1 :=
    Continuous.intervalIntegrable (by fun_prop) _ _
  have i5 : IntervalIntegrable (fun z : ℝ => (1-z^2)^5) volume a 1 :=
    Continuous.intervalIntegrable (by fun_prop) _ _
  constructor
  · have l := intervalIntegral.integral_mono_on (μ := volume) (f := fun z =>
        (3*q^2*(1-z^2)^4 - (1-z^2)^5)/(2*q^3))
        hb (Continuous.intervalIntegrable (by fun_prop) _ _) (kernelContinuous.intervalIntegrable _ _)
        (fun z hz => (h z hz).1)
    rw [intervalIntegral.integral_div, intervalIntegral.integral_sub (i4.const_mul _) i5,
        intervalIntegral.integral_const_mul, int4, int5] at l
    exact l
  · have u := intervalIntegral.integral_mono_on (μ := volume) (g := fun z =>
        ((1-z^2)^4 + q^2*(1-z^2)^3)/(2*q))
        hb (kernelContinuous.intervalIntegrable _ _) (Continuous.intervalIntegrable (by fun_prop) _ _)
        (fun z hz => (h z hz).2)
    rw [intervalIntegral.integral_div, intervalIntegral.integral_add i4 (i3.const_mul _),
        intervalIntegral.integral_const_mul, int4, int3] at u
    exact u

theorem areaMono {a b : ℝ} (hab : a ≤ b) : area b 1 ≤ area a 1 := by
  have hn : 0 ≤ area a b := intervalIntegral.integral_nonneg hab
    (fun z _ => pow_nonneg (Real.sqrt_nonneg _) 7)
  have he : area a b + area b 1 = area a 1 :=
    intervalIntegral.integral_add_adjacent_intervals
      (kernelContinuous.intervalIntegrable a b) (kernelContinuous.intervalIntegrable b 1)
  linarith

theorem normalizer : 0.426 < area 0 1 ∧ area 0 1 < 0.432 := by
  have h := bracket 0 0.95 (by norm_num) (by norm_num) (by norm_num)
  constructor
  · exact lt_of_lt_of_le (by norm_num [lower, prim4, prim5]) h.1
  · exact lt_of_le_of_lt h.2 (by norm_num [upper, prim3, prim4])

theorem tailBracket {r a b q l u : ℝ} (ha : 0 ≤ a)
    (h1 : a ≤ |r|) (h2 : |r| ≤ b) (hb : b ≤ 1) (hq : 0 < q)
    (hl : 0 < l) (hu : 0 < u) (hlo : l*0.432 < lower b q) (hup : upper a q < u*0.426) :
    l < tail11 r ∧ tail11 r < u := by
  have hd : 0 < area 0 1 := by linarith [normalizer.1]
  unfold tail11
  constructor
  · rw [lt_div_iff₀ hd]
    have e := (bracket b q (by linarith) hb hq).1
    linarith [mul_lt_mul_of_pos_left normalizer.2 hl, areaMono h2]
  · rw [div_lt_iff₀ hd]
    have e := (bracket a q ha (by linarith) hq).2
    linarith [mul_lt_mul_of_pos_left normalizer.1 hu, areaMono h1]

theorem bkbTail : 0.60 < tail11 bkb ∧ tail11 bkb < 0.64 := by
  have hn : bkb < 0 := by linarith [bkbBounds.2]
  apply tailBracket (a := 0.168336) (b := 0.168337) (q := 0.92)
  · norm_num
  · rw [abs_of_neg hn]; linarith [bkbBounds.2]
  · rw [abs_of_neg hn]; linarith [bkbBounds.1]
  all_goals norm_num [lower, upper, prim3, prim4, prim5]

theorem srtTail : 0.005 < tail11 srt ∧ tail11 srt < 0.006 := by
  have hn : srt < 0 := by linarith [srtBounds.2]
  apply tailBracket (a := 0.771168) (b := 0.771169) (q := 0.58)
  · norm_num
  · rw [abs_of_neg hn]; linarith [srtBounds.2]
  · rw [abs_of_neg hn]; linarith [srtBounds.1]
  all_goals norm_num [lower, upper, prim3, prim4, prim5]

theorem difficultyTail : 0.011 < tail11 difficulty ∧ tail11 difficulty < 0.012 := by
  have hn : difficulty < 0 := by linarith [difficultyBounds.2]
  apply tailBracket (a := 0.726548) (b := 0.726549) (q := 0.63)
  · norm_num
  · rw [abs_of_neg hn]; linarith [difficultyBounds.2]
  · rw [abs_of_neg hn]; linarith [difficultyBounds.1]
  all_goals norm_num [lower, upper, prim3, prim4, prim5]

theorem easyQSMDTail : 0.28 < tail11 easyQSMD ∧ tail11 easyQSMD < 0.30 := by
  have hn : easyQSMD < 0 := by linarith [easyQSMDBounds.2]
  apply tailBracket (a := 0.353449) (b := 0.353450) (q := 0.87)
  · norm_num
  · rw [abs_of_neg hn]; linarith [easyQSMDBounds.2]
  · rw [abs_of_neg hn]; linarith [easyQSMDBounds.1]
  all_goals norm_num [lower, upper, prim3, prim4, prim5]

theorem consonantsTail : 0.33 < tail11 consonants ∧ tail11 consonants < 0.35 := by
  have hn : consonants < 0 := by linarith [consonantsBounds.2]
  apply tailBracket (a := 0.319096) (b := 0.319097) (q := 0.88)
  · norm_num
  · rw [abs_of_neg hn]; linarith [consonantsBounds.2]
  · rw [abs_of_neg hn]; linarith [consonantsBounds.1]
  all_goals norm_num [lower, upper, prim3, prim4, prim5]

theorem vowelsTail : 0.84 < tail11 vowels ∧ tail11 vowels < 0.87 := by
  have hn : vowels < 0 := by linarith [vowelsBounds.2]
  apply tailBracket (a := 0.061765) (b := 0.061766) (q := 0.95)
  · norm_num
  · rw [abs_of_neg hn]; linarith [vowelsBounds.2]
  · rw [abs_of_neg hn]; linarith [vowelsBounds.1]
  all_goals norm_num [lower, upper, prim3, prim4, prim5]

theorem qualityTail : tail11 quality = 1 := by
  unfold tail11
  rw [qualityExact, abs_zero, div_self (by linarith [normalizer.1] : area 0 1 ≠ 0)]

/-- Bound the sum of squares in a nonnegative capped panel. -/
theorem tickBound {α : Type} (u : Finset α) (x : α → ℤ) (b : ℤ)
    (pos : ∀ i, 0 ≤ x i) (bound : ∀ i ∈ u, x i ≤ b) :
    ∑ i ∈ u, x i ^ 2 ≤ b * ∑ i ∈ u, x i := by
  rw [mul_sum]
  apply sum_le_sum
  intro i hi
  rw [pow_two]
  exact mul_le_mul_of_nonneg_right (bound i hi) (pos i)

/-- Half-dB deficits from 23.5. The mean window and lower SD cutoff suffice. -/
theorem capEleven (x : Fin 11 → ℤ) (pos : ∀ i, 0 ≤ x i) (S Q : ℤ)
    (total : ∑ i, x i = S) (squares : ∑ i, x i ^ 2 = Q)
    (mean : 33 < 10*S ∧ 10*S ≤ 55) (sd : 990 ≤ 4*(11*Q - S^2)) :
    S = 5 ∧ Q = 25 ∧ ∃ i, x i = 5 ∧ ∀ j, j ≠ i → x j = 0 := by
  have top (i) : x i ≤ S := by
    rw [← total]
    exact single_le_sum (fun j _ => pos j) (mem_univ i)
  have cap := tickBound univ x S pos (fun i _ => top i)
  rw [total, squares] at cap
  have h : S = 4 ∨ S = 5 := by omega
  rcases h with h | h
  · rw [h] at cap sd
    omega
  rw [h] at cap sd
  refine ⟨h, by omega, ?_⟩
  have big : ∃ i, 5 ≤ x i := by
    by_contra! small
    have bad := tickBound univ x 4 pos (fun i _ => by have := small i; omega)
    rw [total, squares, h] at bad
    omega
  obtain ⟨i, hi⟩ := big
  have eq : x i = 5 := by have := top i; omega
  refine ⟨i, eq, ?_⟩
  intro j hj
  have rest : x j ≤ ∑ k ∈ univ.erase i, x k :=
    single_le_sum (fun k _ => pos k) (mem_erase.mpr ⟨hj, mem_univ j⟩)
  have add := sum_erase_add _ x (mem_univ i)
  rw [total] at add
  have := pos j
  omega

/-- No such histogram under the same cap with twelve listeners. -/
theorem capTwelve (x : Fin 12 → ℤ) (pos : ∀ i, 0 ≤ x i) (S Q : ℤ)
    (total : ∑ i, x i = S) (squares : ∑ i, x i ^ 2 = Q)
    (mean : 36 ≤ 10*S ∧ 10*S ≤ 60)
    (sd : 297 ≤ 12*Q - S^2 ∧ 100*(12*Q - S^2) ≤ 38148) : False := by
  have top (i) : x i ≤ S := by
    rw [← total]
    exact single_le_sum (fun j _ => pos j) (mem_univ i)
  have cap := tickBound univ x S pos (fun i _ => top i)
  rw [total, squares] at cap
  have h : S = 4 ∨ S = 5 ∨ S = 6 := by omega
  rcases h with h | h | h
  · rw [h] at cap sd
    omega
  · rw [h] at cap sd
    omega
  rw [h] at sd
  have big : ∃ i, 5 ≤ x i := by
    by_contra! small
    have bad := tickBound univ x 4 pos (fun i _ => by have := small i; omega)
    rw [total, squares, h] at bad
    omega
  obtain ⟨i, hi⟩ := big
  have qi : x i ^ 2 ≤ Q := by
    rw [← squares]
    exact single_le_sum (f := fun j => x j ^ 2) (fun j _ => sq_nonneg _) (mem_univ i)
  have eq : x i = 5 := by
    have alt : x i = 5 ∨ x i = 6 := by have := top i; omega
    rcases alt with r | r
    · exact r
    · rw [r] at qi
      omega
  have add := sum_erase_add _ x (mem_univ i)
  rw [total, h, eq] at add
  have bound (j) (hj : j ∈ univ.erase i) : x j ≤ 1 := by
    have rest : x j ≤ ∑ k ∈ univ.erase i, x k := single_le_sum (fun k _ => pos k) hj
    omega
  have tailQ := tickBound (univ.erase i) x 1 pos bound
  have allQ := sum_erase_add _ (fun k => x k ^ 2) (mem_univ i)
  rw [squares, eq] at allQ
  omega

end
end Audit
