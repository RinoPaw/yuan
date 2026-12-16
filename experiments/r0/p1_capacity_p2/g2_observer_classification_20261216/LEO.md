# Leo 查档草案｜定版交付核对（仅供审）

固定 [932ca0f](https://github.com/RinoPaw/yuan/commit/932ca0ff58b18691cf6c90f96229b8d43d9006ce) 的 [leo_readonly.py](../p2_closeout_review_20261216/leo_readonly.py)。**520 行，SHA‑256 `d3a1beb9416a0424713277acfba1580bb48caa3a67147661e3f67be184924ff0`**，与该提交清单全同。本轮未改 checker；[补测附件](test_leo_extra.py) 101 行，SHA‑256 `4cae4ce25fcbc13fff09845e87263bb274efa8c8323b7a558a1aa7bfc84bbedd`。这不是给 Leo 的运行要求，未另发、未查其电脑或任何真实档案。

## 只读保证的静态边界

|核对项|固定版本所做和不做|
|---|---|
|不开扫|[64–161、270–336 行](../p2_closeout_review_20261216/leo_readonly.py#L64-L161)：限一个**明确授权**的稳定项目导出根，stdin 小 JSON 只选 18 个固定引用；不接受自定义搜索/通配/哈希，不列举目录、不递归。路径成分逐级 no-follow；拒绝所列敏感目录、链接/硬链接、特殊文件与选定根下跨设备项。安全 POSIX 能力缺失则停。不把这些检查当任意目录的授权或系统级沙箱；不要求改用 WSL。|
|无实物写、删、网络|[170–223、270–340、498–520 行](../p2_closeout_review_20261216/leo_readonly.py#L170-L223)：实物入口只读描述符、`rb`、分段散列及 stdout/stderr 状态；没有写/删/解包、转发或网络调用。运行建议用 `python3 -I -B` 隔离并禁用字节码写入；不承诺 OS 不更新 atime。`--self-test` 与本补测明确只创建并清理临时合成夹具，不走实物查档。|
|只取准确成员|[252–267、300–327 行](../p2_closeout_review_20261216/leo_readonly.py#L252-L267)：ZIP 必先命中固定整包指纹，再读中央目录元数据，仅读所选准确成员内容；不解包。重复同名、链接、尺寸异常或不支持格式不当查无。预算是代码检查，不是 OS 硬超时。|
|只输出证据状态|[226–248、338–340 行](../p2_closeout_review_20261216/leo_readonly.py#L226-L248)：对固定名称验字节；不回显导出根、文件内容或未知指纹。查无只相对到达的准确范围，未查／无权限／不提供／未知分开。输出 `evidence_binding=NOT_ASSESSED`，不认定同作业读取、CAL 事前顺序或门级签收。|

## 四项新增合成回归，云端 4/4

|合成夹具|预期 = 实测|
|---|---|
|允许名是指向导出根内同字节合成文件的符号链接|`NOT_CHECKED / LINK_OR_NON_REGULAR`，断言未调用内容散列。|
|在准确读入口注入 `PermissionError`|`INACCESSIBLE / PERMISSION`，不是查无；不声称实测了 Leo 的权限。|
|正确字节只在错误文件名；再以另一固定件的字节写到被查名|先 `NOT_FOUND_IN_SCOPE / EXACT_LOCAL_FILE_ABSENT`；再 `HASH_DIFFERENT / NOT_REFERENCE_BYTES`。两次均只请求准确名，未读取别名。|
|两份不同准确名用同一摘要；再置入同名、同字节的重复 ZIP 成员|两个明确点选的准确名各 `HASH_MATCH / REFERENCE_BYTES_ONLY`，未选不读，不能据相同摘要合并来源；重复 ZIP 成员 `UNKNOWN / AMBIGUOUS_ZIP_MEMBER`。|

本次用固定脚本原样副本在云端运行附件；复现可在本归档目录运行：

~~~sh
sha256sum ../p2_closeout_review_20261216/leo_readonly.py
python3 -I -B test_leo_extra.py ../p2_closeout_review_20261216/leo_readonly.py
~~~

原归档 14 例与本次 4 例分报。不重传原 ZIP；仍只追 A/EQ 同作业补表实读的向量绑定与 CAL 首提议前查重/本地确认/实际构建。只有原件仍缺、确阻父门且各自前置成立才另请 R1/R2；查档草案不请票、不追认旧事前验收。P2 HOLD，不启 G1/G2。
