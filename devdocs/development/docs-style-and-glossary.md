# User documentation style guide and glossary

## 1. Purpose and scope

This guide governs user-facing documentation in `docs/`, which opens from the
GUI's **Help > Documentation** menu. English (`docs/`) is the source of truth.
The Japanese rules and glossary below apply once the Japanese translation
(Sphinx gettext `.po` catalogs, to be added in a separate PR) is introduced.

**Audience:** engineers who know basic aerodynamics but not Panel Solver's
internals. Write in plain, everyday language in both English and Japanese.

## 2. Writing rules (English and Japanese)

- **Short sentences.** Keep one idea per sentence. Split long conditional or
  parenthetical clauses.
- **User actions and results first.** Lead with what the user does and sees;
  put caveats, edge cases, and formulas after.
- **One topic, one home.** Explain each concept in one place and link to it
  from other pages instead of repeating paragraphs.
- **No padding or repeated reassurance.** Cut filler such as "no specialist
  knowledge is required" and do not restate the same sentence in other words.
- **Explain a technical term once.** Define kept terms at their main section or
  in `docs/reference/glossary.md`, then reuse the term and link when helpful.
- **`docs/` vs `devdocs/`.** Put user tasks, input/output contracts, physical
  equations, and model limits in `docs/`. Put internal architecture, worker
  scheduling and cache internals, and implementation edge cases in `devdocs/`
  (such as `devdocs/architecture/detailed-user-behavior.md`). Never link from
  `docs/` into `devdocs/`.
- **One concept, one term.** Use the glossary term consistently; do not vary
  synonyms for style.

### Before and after examples

Simplifying must never make a sign, direction, unit, or condition ambiguous.

**English** (based on `docs/methods/ray-shielding.md` and
`docs/reference/summary-csv.md`):

- *Before:* "The resolved unit freestream direction points in the direction in
  which the freestream travels."
- *After:* "The unit flow vector points the way the flow travels (downstream)."
- *Before:* "Monotonic elapsed time over the same per-case interval, including
  optional VTP handling and excluding the final batch Summary CSV write."
- *After:* "Elapsed time for this case, including writing its VTP file (if
  enabled) but not the final Summary CSV."

**Japanese** (made-up stiff translations of `docs/guides/batch-runs.md` and
`docs/guides/preparing-cases.md`, followed by plain Japanese):

- *Before:* 「当該ケースの計算に際して、キャンセルの有無はケース間で確認されるため留意されたい。」
- *After:* 「キャンセルはケースとケースの間で確認されます。実行中のケースが終わってから停止します。」
- *Before:* 「`stl_path` に記載された相対パスは、コマンドを実行したフォルダではなく、ケース表を包含するフォルダに対して相対的に解釈される。」
- *After:* 「`stl_path` の相対パスは、コマンドを実行したフォルダではなく、ケース表があるフォルダを基準にします。」

## 3. Japanese style rules

- **Tone:** Use polite, clear **です・ます調** in prose. Use concise noun
  phrases in headings and table cells.
- **No word-for-word translation:** Restructure English passive voice and
  noun-heavy clauses into natural Japanese while preserving exact meaning.
- **Punctuation:** Use full-width `、` and `。`, and full-width parentheses
  `（）` in Japanese prose.
- **Spacing:** Put one half-width space between Japanese text and half-width
  ASCII words, numbers, or inline code (e.g., `Mach > 1 の条件`, `10 ケース`).
  Do not add a space next to Japanese punctuation (`、`, `。`, `（`, `）`).
- **Numbers and units:** Use half-width digits, `.` for decimals, and a space
  before SI unit symbols (`10 m`, `300 K`, `0–1000 km`). Omit the space before
  `°` and `%` (`10°`, `30%`).
- **Everyday wording:** Avoid stiff bureaucratic or legalistic kanji compounds:

| Avoid | Use instead |
|---|---|
| 当該 | その / 対象の |
| 〜に際して | 〜するとき / 〜のときに |
| 〜を実施する | 〜を実行する / 〜を行う |
| 担保する | 保つ / 保証する |
| 留意されたい / 参照されたい | 注意してください / 〜を参照してください |
| 押下する | クリックする / 押す / 選ぶ |
| 格納する | 保存する / 入れる |
| 既定値 | デフォルト |
| 任意の（= any） | どの〜でも / 自由な（必要時のみ「任意の」） |

## 4. Never translate

Keep all of the following verbatim in English in both languages:

- **CSV column names:** e.g., `case_id`, `stl_path`, `stl_scale_m_per_unit`,
  `Aref_m2`, `CA`, `CD`, `CL`, `delta_CA`, `scope`, `vtp_path`.
- **VTP field names:** e.g., `cp`, `normal_traction_coeff`,
  `tangential_traction_coeff`, `shielded`, `theta_deg`, `C_face_stl`,
  `case_signature`.
- **CLI commands, subcommands, and options:** e.g., `panelsolver fmf`,
  `panelsolver-gui hypersonic`, `sectional-loads`, `sectional-cp`, `--input`,
  `--workers`, `--checkpoint-every-cases`.
- **Code, Python API names, and environment variables:** e.g., `FMFCase`,
  `solve_fmf`, `compute_sectional_loads`, `PANELSOLVER_SHIELD_BATCH_SIZE`.
- **File names and paths:** e.g., `basic.csv`, `geometry/plate.stl`,
  `outputs/<case_id>.vtp`.
- **Literal input/output values:** e.g., `beta_sin`, `beta_tan`, `bank`,
  `newtonian`, `modified_newtonian`, `tangent_wedge`, `tangent_cone`,
  `prandtl_meyer`, `shield`, `auto`, `rtree`, `embree`, `total`, `component`,
  `completed`, `failed`, `cancelled`.
- **GUI labels:** The GUI is English only. Write every menu path, button,
  checkbox, column header, and dialog title exactly as shown in the UI, in
  **bold** (e.g., **File > New from Example**, **Run Selected Cases**,
  **Open VTP...**, **Shielded transparent**, **Retry Save...**). On first use
  in a Japanese page, add a brief Japanese gloss in parentheses when helpful,
  e.g., **Run Selected Cases**（選択したケースを実行）.

## 5. English–Japanese glossary

Use one Japanese term per concept. Entries marked `†` have a plausible
alternative term and may be adjusted by the owner before translation begins.

### Workflow and GUI

| English | Japanese | Meaning / note |
|---|---|---|
| case | ケース | One calculation (one row of a case table). |
| case table | ケース表 | CSV, XLSX, or XLSM input file with one case per row. |
| solver | ソルバー | `the FMF solver` / `FMF ソルバー`, `the Hypersonic solver` / `Hypersonic ソルバー`. Avoid "flow domain" or "domain" for this meaning in new or rewritten prose. CLI/GUI names `fmf` and `hypersonic` are unchanged (ADR 0011); where CLI help or GUI still prints `Domain`, quote it as shown until changed. |
| flow regime | 流れの種類 | The physical flow condition itself (free-molecular vs. hypersonic continuum). |
| run | 実行 | Running one or more cases (CLI or GUI). |
| worker | ワーカー | Parallel execution slot (`--workers` / **Workers**). |
| checkpoint | チェックポイント | Intermediate Summary CSV save during a long run. |
| workspace / working folder | 作業フォルダ | Folder holding a copied example or user case table and its `outputs/`. |
| Viewer | **Viewer**（ビューアー） | GUI 3D result pane; keep **Viewer** when naming the UI area. |
| Diagnostics | **Diagnostics**（診断ログ） | GUI log pane for warnings and errors; keep **Diagnostics** for the UI label. |
| sectional loads | 断面荷重† | Strip-integrated force and moment coefficients along an axis. |
| sectional Cp | 断面 Cp | Panel `cp` (or FMF `normal_traction_coeff`) along parallel cut planes. |
| component | コンポーネント | One STL file in a multi-STL case (`component_id` `0`, `1`, ...). |

### Geometry

| English | Japanese | Meaning / note |
|---|---|---|
| panel / face | パネル | One triangle of the STL mesh (use 面要素 only if distinguishing mesh topology). |
| outward normal | 外向き法線 | Unit normal pointing out of the body (`n_out`). |
| winding | 頂点順序 | Consistent triangle vertex order defining normal direction. |
| watertight | 閉じたメッシュ | 隙間や穴がないメッシュ; non-watertight meshes warn (`Mesh is not watertight`, kept in English) and still run. |
| degenerate triangle | 縮退三角形 | Zero-area or collapsed triangle; stops the case with an error. |
| open surface | 開いた面 | Non-closed mesh such as a flat plate; opposite of 閉じたメッシュ. User must verify normal side. |

### Aerodynamics and physical models

| English | Japanese | Meaning / note |
|---|---|---|
| angle of attack | 迎角 | Pitch angle relative to flow (`alpha_deg` in `beta_sin`/`beta_tan`). |
| sideslip (angle) | 横滑り角 | Lateral flow angle (`beta_or_bank_deg` in `beta_sin`/`beta_tan`). |
| bank (angle) | バンク角 | Roll angle about `+X_STL` (`beta_or_bank_deg` in `bank` mode). |
| reference area | 代表面積 | `Aref_m2`, used to normalize force and moment coefficients. |
| reference length | 代表長さ | `Lref_Cl_m`, `Lref_Cm_m`, `Lref_Cn_m` for roll, pitch, and yaw moments. |
| moment reference point | モーメント基準点 | Point (`ref_x_m`, `ref_y_m`, `ref_z_m`) about which moments are computed. |
| body axes | 機体軸 | `(X_body, Y_body, Z_body) = (-X_stl, +Y_stl, -Z_stl)`; used for `CA`, `CY`, `CN`, `Cl`, `Cm`, `Cn`. |
| stability axes | 安定軸 | Body axes rotated by `alpha_stability_deg`; used for `CD` and `CL`. |
| STL frame / STL axes | STL 座標系 / STL 軸 | Coordinate system of the input STL; zero-attitude flow is along `+X_STL`. |
| axial force | 軸力 | Body-axis force along `-X_body` (`CA`). |
| normal force | 垂直力 | Body-axis force along `-Z_body` (`CN`). |
| side force | 横力 | Body-axis force along `+Y_body` (`CY`). |
| lift | 揚力 | Stability-axis lift (`CL`). |
| drag | 抗力 | Stability-axis drag (`CD`). |
| traction | 表面力 | Local load per unit area on a panel (`traction_coeff_stl`). |
| normal traction | 法線表面力 | Pressure-like component opposite outward normal (`normal_traction_coeff`). |
| tangential traction | 接線表面力 | Shear (friction) component along in-plane flow (`tangential_traction_coeff`, FMF only). |
| pressure coefficient | 圧力係数 | Dimensionless local surface pressure `Cp` (`cp`). |
| windward / leeward | 風上側 / 風下側 | Panel facing into the flow ($\mu > 0$) vs away from it ($\mu \le 0$). |
| ray shielding | 遮蔽 | Geometric occlusion test (`shielding_on=1`, FMF and Hypersonic). Explain on first use: 「遮蔽（ほかの部分の陰になり、流れが直接当たらないパネルの荷重を 0 にする処理）」. Reserve 遮蔽 for `shielding_on`; never use it for `leeward_eq=shield`. English stays "ray shielding". |
| `leeward_eq=shield` | 風下側 `Cp = 0`（`leeward_eq=shield`） | Hypersonic leeward rule setting `Cp = 0` by panel orientation; **not** ray shielding (`shielding_on=1`). Never call this 遮蔽. |
| speed ratio | 速度比 | Molecular speed ratio `S = V_inf / sqrt(2 R Ti)` (FMF Mode A). |
| wall temperature | 壁面温度 | Surface temperature `Tw_K`; FMF uses it as reflected molecular temperature. |
| diffuse reflection | 拡散反射 | Sentman assumption: molecules re-emit diffusely with complete thermal accommodation (`T_r = T_w`). |
| Newtonian / Modified Newtonian | ニュートン流近似 / 修正ニュートン流近似 | Impact pressure models (`newtonian`, `modified_newtonian`); avoid ニュートン法 (Newton–Raphson). |
| tangent wedge | Tangent Wedge 法 | Local 2D weak oblique-shock pressure model (`tangent_wedge`). [森田・土屋（東京大学）](https://jaxa.repo.nii.ac.jp/record/3500/files/AA1630031025.pdf) writes 「Tangent Wedge 法」 in running text. Explain on first use: パネルの傾きと同じ角度のくさびに当たる流れで圧力を見積もる方法. |
| tangent cone | Tangent Cone 法 | Local Taylor–Maccoll conical-flow pressure model (`tangent_cone`). No Japanese source was found for Tangent Cone, so it follows the same pattern as Tangent Wedge 法. Explain on first use: パネルの傾きと同じ角度の円錐に当たる流れで圧力を見積もる方法. |
| Prandtl–Meyer expansion | プラントル・マイヤー膨張 | Isentropic leeward expansion model (`prandtl_meyer`), bounded by vacuum `Cp`. |
| detached shock | 離脱衝撃波 | Shock detached above max turning angle; note that tangent methods use a continuous pressure interpolation to `Cp_max`, not a detached-shock solution. |

## 6. Reviewer checklist

- [ ] Numbers, units, signs, defaults, and validity conditions (e.g., `Mach > 1`, `0–1000 km`, `(-180°, 180°]`) match between English and Japanese.
- [ ] All fixed identifiers (CSV columns, VTP fields, CLI options, literal values, file names) remain verbatim in English.
- [ ] Every GUI label matches the actual UI verbatim in **bold**, with a short Japanese gloss on first use where helpful.
- [ ] Glossary terms are used consistently (one Japanese term per concept); `leeward_eq=shield` is clearly distinguished from ray shielding (`shielding_on=1`), and 遮蔽 is reserved for `shielding_on`.
- [ ] New or rewritten prose uses "solver" / ソルバー (not "flow domain" or "domain") and "flow regime" / 流れの種類 for the physical condition.
- [ ] Japanese text uses です・ます調, everyday words (no avoided kanji compounds), and natural sentence structure rather than word-for-word translation.
- [ ] Internal implementation details stay in `devdocs/`, and `docs/` has no links into `devdocs/`.
- [ ] Ownership and link checks pass: `uv run pytest tests/unit/test_documentation_ownership.py`.
