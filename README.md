# SnapGene 蛋白质双序列比对

给 Codex 两份蛋白质 FASTA，获得一份中文彩色比对报告和可以继续分析的序列文件。适合比较两条蛋白的全长相似性，或检查参考蛋白上的已知残基在另一条序列中对应哪一位。

这是独立开发的 Codex Skill。仓库只提供代码和虚构示例，不包含 SnapGene、MUSCLE、字体、授权密钥或研究数据。

## 1. 安装与试用

下载仓库 ZIP 并解压，把含 `SKILL.md` 的文件夹命名为 `snapgene-protein-alignment`，放入个人技能目录 `~/.codex/skills/`。如果设置了 `CODEX_HOME`，使用其中的 `skills` 目录。重新打开 Codex 会话。也可直接进入解压后的目录运行脚本。

推荐使用 Python 3.12。在技能目录中执行以下命令，确保后续使用同一个 Python 环境。

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python align.py demo-a.fasta demo-b.fasta --out demo-result --sites 8 16 28 --shuffle 99
```

打开 `demo-result/report.pdf`。示例全局比对有 1 个空位列。重复运行时请给 `--out` 换一个尚不存在的目录。示例使用 Biopython，不需要安装 SnapGene。

在 Codex 对话中可以直接这样写。

> 使用 $snapgene-protein-alignment 比较我附上的两个 FASTA，第一条为参考。用 SnapGene 全局比对和 MUSCLE 交叉核验，标出参考序列第 8、16、28 位。导出中文 PDF、ALN 和原生文件，分析亲缘关系并说明证据局限。

请将编号换成你的实际位点。没有要标出的残基时可以省略。文件可用 `.txt`、`.fa` 或 `.fasta`，每份一条带有 `>` 标题的 UTF-8 蛋白质序列。脚本接受 20 种标准氨基酸，拒绝空序列、已有空位、未知符号、终止符以及仅含 A/C/G/T 的疑似 DNA。不会自动截短或替换输入。

## 2. 用 SnapGene 完成双序列比对

下列步骤在 Windows 的 SnapGene 6.0.2 中验证过。不同版本菜单可能略有变化。需要桌面软件和可用许可。Codex 有电脑操作能力时可协助操作，也可自行导出后把结果交给脚本。

1. 在 **工具 → 比对序列 → 比对两个蛋白质序列**（Align Two Protein Sequences）中，依次选择参考 A 和待比较 B。确认长度与标题。该版本的多序列窗口至少需要三条序列。
2. 只勾选 **Global alignment (Needleman-Wunsch)**。打开设置，选 BLOSUM62，空位开启罚分 10，延伸罚分 1。点击比对。
3. 记录右侧的比对长度、相同位点、相似位点和空位。用 **文件 → 另存为** 保存为 `pair.praln`，放在输出目录之外。
4. 在 SnapGene 安装目录中查找 `Tools/muscle/muscle.exe`，确认是 MUSCLE 3.x。脚本用它单独比对同一对序列。下方 Windows 路径仅作示例，请根据安装位置更换。

```powershell
python align.py A.txt B.txt --praln pair.praln --muscle "D:\SnapGene\Tools\muscle\muscle.exe" --sites 8 16 28 --shuffle 999 --seed 103 --font "C:\Windows\Fonts\msyh.ttc" --out first-pass
```

检查 `first-pass/results.json` 并结合蛋白注释判断。生成正式 PDF 时沿用同一组参数，把目录改成 `--out final-report`，再加上 `--note "这里填写经核对的亲缘性分析和位点解释"`。解读限 260 字、最多 3 行。Codex 使用 Skill 时会根据实际结果撰写。单独运行脚本不会自动查库或判定同源关系。

### 可选运行方式

| 手头的材料 | 选择 |
| --- | --- |
| 只有 FASTA | 省略 `--praln` 和 `--muscle`，用 Biopython 独立进行全局比对 |
| 还有 MUSCLE 3.x | 添加 `--muscle` 和程序路径，同时得到两套结果 |
| 原生格式不兼容 | 将同参数全局比对导出为含空位的双记录 FASTA，按 A、B 顺序传入 `--aligned pair.fasta`，替代 `--praln` |
| 不做随机对照 | 使用 `--shuffle 0` |
| 中文无法显示 | 用 `--font` 指定可嵌入、含中文字形的 TrueType 字体。缺省 STSong-Light 依赖阅读器的中文支持 |

## 3. 查看结果

| 文件 | 用途 |
| --- | --- |
| `report.pdf` | 首页汇总，后续每页最多 420 列。黄色为相同，浅青为正分替换，灰色为空位，蓝线为所选参考位点 |
| `global.aln` | Clustal 格式的全局比对，A 和 B 对应输入顺序 |
| `muscle.aln` | 指定 MUSCLE 时生成的 Clustal 比对 |
| `global.praln` | 仅在导入受支持的原生比对时复制，可用 SnapGene 打开 |
| `results.json` | 输入名称、各方法计数、覆盖率、最长连续相同区段、残基映射和随机检验 |

**怎样读百分比？** 一致性是完全相同的列数除以全部列数。相似性是 BLOSUM62 得分大于零的列数除以全部列数，包含相同残基。空位比例也用全部列作分母。JSON 中比例为 0 到 1 的小数。`ungapped_identity` 只计算双方都有残基的列。`coverage` 分别用这类列数除以 A、B 的原始长度。

**怎样读位点？** `--sites` 使用 A 的原始编号，从 1 开始。`sites` 中的 `column` 是带空位的比对列，`B` 是对方的残基和原始编号，空位显示为 `null`。相邻标注过密时 PDF 保留蓝线，完整映射见 JSON。PDB 中的序号可能受标签、插入码或突变影响，应先对照结构实体的完整序列。

**怎样解释随机对照？** 固定 A，用 NumPy PCG64 打乱 B 后重新全局比对，默认 999 次、种子 103。经验 P 值为（达到或超过原始得分的次数 + 1）/（重复次数 + 1）。它检验在固定组成下随机排列能否产生类似得分。低复杂度、重复结构或局部结构域可能影响解释。两条序列无法独立确定系统发育分支，也不能据此直接认定酶的底物特异性。

## 4. 核验与排错

- 原生文件读取只针对已验证的 SnapGene 6.0.2 单个全局比对布局。短于 40 aa 的输入、完全相同的序列或其他布局请使用 `--aligned`。程序会复核去空位序列及全局最优分数。同分最优解可能采用不同的空位位置。
- MUSCLE 3.x 使用 `-in` 和 `-out` 参数。其他大版本可能不兼容。仅使用自己信任的本地程序。
- 报告数值不一致时，先检查是否选择了局部比对、是否计入末端空位、输入顺序与版本是否一致。两种方法分别报告，避免混用分母。
- 输出目录已存在时脚本会停止。处理未公开数据时请把结果存放在代码仓库之外。PDF、ALN、原生文件和 JSON 都可能含有研究信息。

方法参考见 [MUSCLE 原始论文](https://doi.org/10.1093/nar/gkh340) 和 [Pearson 的序列同源性判读综述](https://pmc.ncbi.nlm.nih.gov/articles/PMC3820096/)。
