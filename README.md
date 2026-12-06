# HIV 数据分析与预测系统

基于 Django 构建的艾滋病疫情数据分析平台，整合国家疾控 2004–2020 年 31 省份统计数据与 HIV 病毒核苷酸序列，做趋势建模、序列预测与可视化呈现。

> Django 4.2 · TensorFlow/Keras · XGBoost · Pyecharts · MySQL
> 2024 年第 16 届中国大学生计算机设计大赛 · 省级三等奖

---

## 一、做了什么

| 模块 | 内容 | 实现位置 |
|---|---|---|
| 疫情数据看板 | 31 省份发病与死亡趋势、区域对比 | `templates/` + Pyecharts |
| 病毒载量回归 | 由核苷酸序列预测病毒载量 | `user/predict_virus.py`（双向 LSTM） |
| 治疗响应分类 | 判断是否属于治疗响应者 | `user/predict_virus.py`（CNN 二分类） |
| CD4 指标回归 | 由序列预测 CD4 细胞计数 | `user/predict_cd4.py`（XGBoost） |
| 统计分析 | SARIMA 时序建模、气象因子相关性 | **SPSS（离线完成）** |

## 二、关于统计部分的说明

项目里的 SARIMA 差分定阶、季节性调参、以及气象因子与发病率之间的皮尔逊相关系数（|r| 最高 0.973），**是在 SPSS 里完成的**，结论沉淀为报告与图表，没有对应的 Python 实现。

仓库里能跑的代码只有序列模型与可视化两条线。面试若被问到统计部分，据实说明工具即可——用 SPSS 做时序建模是常规做法，没必要包装成手写实现。

## 三、序列模型

数据：`user/training_data.csv`，1000 条样本 × 6 列

```
PatientID, Resp, PR Seq, RT Seq, VL-t0, CD4-t0
1, 0, "CCTCAAATCA...", "CCCATTAGTC...", 4.3, 145
```

- **PR / RT Seq**：HIV 蛋白酶区与逆转录酶区的核苷酸序列（字符级）
- **VL-t0**：初始病毒载量（回归目标）
- **CD4-t0**：初始 CD4 计数（回归目标）
- **Resp**：是否为治疗响应者（二分类目标）

### 3.1 病毒载量回归（双向 LSTM）

```
Tokenizer(char_level=True, max_sequence_length=1000)
  → Embedding(100)
  → Bidirectional(LSTM(128, return_sequences=True))
  → LSTM(64)
  → Dropout(0.5) → Dense(64, relu) → Dense(1)
```

训练配置：Adam lr=1e-4、loss=mse、50 epochs、batch 32，配合 `EarlyStopping(patience=5)`、`ReduceLROnPlateau(factor=0.1, patience=3)` 与手工 step decay。

**验证 MSE 0.599**（`user/model/rnn_model.keras`，3.7 MB）

### 3.2 治疗响应分类（CNN）

```
Embedding(128) → Conv1D(64, kernel=5) → MaxPooling1D(4)
  → Flatten → Dense(64, relu) → Dense(1, sigmoid)
```

10 epochs，`user/model/cnn_model.keras`（12 MB）

### 3.3 CD4 回归（XGBoost）

同一份 1000 维字符序列输入梯度提升树：

```python
XGBRegressor(max_depth=3, learning_rate=0.1, n_estimators=100, objective='reg:linear')
```

**验证 RMSE 0.122**（`user/model/path_to_saved_model.pkl`）

## 四、跑起来

```bash
pip install -r requirements.txt      # 核心依赖（完整 freeze 见 requirements-full.txt）

python manage.py migrate
python manage.py runserver
# → http://127.0.0.1:8000
```

预测页需要上传 CSV（格式与 `user/training_data.csv` 一致），系统会同时输出病毒载量曲线、CD4 曲线与响应者占比三张图。

## 五、目录

```
djangoProject3/
  user/
    views.py             # 路由与页面逻辑
    predict_virus.py     # LSTM 回归 + CNN 分类
    predict_cd4.py       # XGBoost 回归
    model/               # 训练好的权重与预处理器
    training_data.csv    # 1000 条训练样本
  templates/             # 30 个省份页 + 分析页 + 登录注册
  static/                # 样式与背景图
manage.py
```

## 六、已知限制

- 样本仅 1000 条，且为单一数据集，跨人群泛化未验证
- 序列模型按字符级编码，未使用预训练的生物序列模型（如 DNABERT）
- 30 个省份页面是静态模板，未做成参数化视图
- 统计部分依赖 SPSS，仓库内无可复现脚本
