# 第一个研究复现：Iris 分类基准

**问题：** 固定分层交叉验证下，两个简单模型是否比多数类基线更准确？

数据：150 条 Iris 公开样本，4 个特征，3 类。来自 scikit-learn 自带的 Iris 数据（[UCI 数据来源及许可](https://archive.ics.uci.edu/dataset/53/iris)）；实际使用的是安装版本的数据，未宣称与其他发布版本逐字节相同。本例不重新分发原数据。

方法：5 折分层交叉验证；随机种子 42；未调参；标准化仅在训练折拟合；主要指标为准确率。

运行：

```bash
python -m pip install -r examples/requirements.txt
python examples/iris_baseline.py
```

## 实际运行结果

| 模型 | 平均准确率 | 折间样本标准差 |
|---|---:|---:|
| majority_baseline | 33.33% | 0.00% |
| logistic_regression | 95.33% | 5.06% |
| knn_5 | 97.33% | 2.79% |

环境：Python 3.13.5、scikit-learn 1.8.0、NumPy 2.3.5。完整五折结果见 [iris_results.json](iris_results.json)。折间标准差不是独立样本置信区间。

**解释：** 在这个简单且规模很小的数据集与固定方案下，两个分类器都超过多数类基线。不能据此推断所有任务中的模型优劣，也不能证明模型具有普遍科学能力。没有独立外部验证集，未进行显著性检验，不声称原创研究发现。

AI 使用声明：本教学示例的代码与报告由 AI 协助生成，数值来自实际执行的 Python 程序；读者仍应独立核查数据、代码和结论。
