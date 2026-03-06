目前只是初版，一些预处理和调参以及图片列的处理还没有做，后续应该会再交一个终版（后期：图像列的处理太烦了，来不及看了，还是等以后学了神经网络再来处理吧）
>鉴于本人纯萌新，训练数据只考虑了train.csv一个文件，如果做的较菜请多多谅解😅
## 1.读取压缩包中的内容
使用pandas库~~和zipfile库~~读取（本来用了zipfile库，但后来发现操作有点繁琐，尤其是zip嵌套zip读取图片那块，所以干脆解压出来直接读取了）
除去'item_id', 'user_id'两列
令y=deal_probability，x=其余列

## 2.混合类型数据表的处理（使用ColumnTransformer处理）
1. 类别列——独热编码（param_2和param_3的缺失值太多，直接不做考虑）
2. 日期时间型——提取时间特征+标准化（观察发现所有的activation_date都是在2017.3之内，故只需提取day的时间特征）
3. 数值列——标准化（StandardScaler）
4. 文本类——TF-IDF处理（需注意tfidf不能同时处理两列数据，不然会报错😭，应在preprocessor中每列分别设置一行/手动合并两列）+标准化处理（因为TF-IDF得到的是稀疏矩阵，为了不破坏稀疏性，需设置with_mean=False，使其只做缩放而不做中心化）
5. 缺失值——类别列选择众数，数值列选择中值，文本列填充‘ ’

## 3.模型选择
~~鉴于本题是回归问题且数据量较大，选择LinearRegression模型(想用SGDRegressor的，但不知道为什么rmse很高，看看之后能不能再优化吧)~~
>针对上述问题，在查阅资料后发现应该是对SGDRegressor的参数未调优导致的，因此我后面对它进行了超参数调优

鉴于本题庞大的数据量+回归问题，故选择SGDRegressor模型进行处理
但鉴于SGDRegressor对特征的尺度非常敏感，需仔细控制每种数据的尺度，不然rmse一不小心就会飙到十几亿（别问我怎么知道的😂）

## 4.预处理
对train.csv的预处理操作要再对test.csv用一遍！！！

## 5.超参数调优（GridSearchCV网格搜索）
我打算对
```py
preprocessor=ColumnTransformer([
    ('num', num_pipe, num_col),
    ('cat', cat_pipe, cat_col),
    ('txt1', txt_pipe, 'title'),
    ('txt2', txt_pipe, 'description')
])
```
里的txt_pipe和SGDregressor中的`alpha` `penalty` `eta0`和 `max_iter`进行网格搜索调参
经调优发现，SGDRegressor的rmse过高的原因应该是alpha正则化强度过低，导致模型过拟合、权重太高。当alpha设为100及以上时，rmse降回到0.26的正常值。
但这时我又发现模型给出的预测值全是相同的（这都有0.26？🤔）且不管怎么调整其他参数给出的数值都没有变化，此时我意识到alpha可能过高导致模型过于简单，也就是欠拟合了。于是乎，我又重新做了一次GridSearchCV。。。测试后发现当alpha降到0.1的时候，模型恢复了正常且rmse最低，给出的数值又呈现波动状了。
补充：在设置网格参数时，如果不确定最佳参数的区间，不妨在第一次把参数的间距拉的大一些，后续再缩小进行精确的查找（类二分原理）。
注意事项：
1. scoring——回归问题用负MSE！不能直接用MSE（因为GridSearchCV 总是试图最大化评分函数，而mse效果越好数值越小）
2. n_jobs=-1——（最好不要使用Jupyter Notebook运行代码，将代码保存为.py文件后再运行）当数据量很大或预处理复杂时，使用并行计算可能会遇到MemoryError（内存不足）和_pickle.PicklingError（PicklingError: Could not pickle the task to send it to the workers.）。这时应将n_jobs设为1，改为单进程，或减少一次调优时自定义参数网格中的参数（如果嫌速度慢可减少交叉验证的折数）。

## 6.多项式工程
即便进行了超参数调优，SGDregressor的rmse还是高于LinearRegression，因此在搜索了相关资料后，我打算用多项式工程（PolynomialFeatures模块）对模型进行优化，让模型学习到特征间的交互作用，并使用超参数调优确定多项式特征中最佳的`degree` `interaction_only` `include_bias`。

## 7.尾记
虽然多项式工程成功使submission的rmse降低了0.01，但还是比linearregression的rmse高了不少，本人思来想去实在想不出优化的方法了，所以最后还是使用了linearregression作为回归的模型。