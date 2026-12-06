import math
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from keras.callbacks import EarlyStopping, ReduceLROnPlateau
from keras.callbacks import LearningRateScheduler
from keras.layers import Embedding, LSTM, Dense, Dropout, Bidirectional
from keras.models import Sequential
from keras.optimizers import Adam
from keras.preprocessing.sequence import pad_sequences
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.preprocessing.text import Tokenizer

# 1. 数据预处理
data = pd.read_csv('training_data.csv')

# 清洗数据：将 NaN 替换为特殊标记，并确保两列都是字符串类型
data['PR Seq'].fillna('N', inplace=True)
data['RT Seq'].fillna('N', inplace=True)
data['PR Seq'] = data['PR Seq'].astype(str)
data['RT Seq'] = data['RT Seq'].astype(str)

# 合并文本列进行tokenizer的fit_on_texts操作
texts = data['PR Seq'] + ' ' + data['RT Seq']

# 设置最大序列长度
max_sequence_length = 1000  # 根据实际情况调整

tokenizer = Tokenizer(lower=True, char_level=True)  # 考虑字符级别的编码
tokenizer.fit_on_texts(texts)

sequences = tokenizer.texts_to_sequences(texts)
padded_sequences = pad_sequences(sequences, maxlen=max_sequence_length, padding='post', truncating='post')

# 转换目标变量
scaler_virus_load = MinMaxScaler()
scaler_cd4_count = MinMaxScaler()
virus_load_scaled = scaler_virus_load.fit_transform(data[['VL-t0']].values)
cd4_count_scaled = scaler_cd4_count.fit_transform(data[['CD4-t0']].values)
y = np.hstack((virus_load_scaled, cd4_count_scaled))

# 划分数据集
X_train, X_val, y_train, y_val = train_test_split(padded_sequences, y, test_size=0.2, random_state=42)

# 2. 构建RNN模型
model = Sequential()
model.add(Embedding(input_dim=len(tokenizer.word_index) + 1, output_dim=100))
model.add(Bidirectional(LSTM(128, return_sequences=True)))
model.add(LSTM(64))
model.add(Dropout(0.5))
model.add(Dense(64, activation='relu'))
model.add(Dense(64, activation='relu'))  # 添加额外的Dense层
model.add(Dense(2, activation='linear'))


# 定义学习率调度器
def step_decay(epoch):
    initial_lrate = 0.001
    drop = 0.5
    epochs_drop = 10.0
    lrate = initial_lrate * math.pow(drop, math.floor((1 + epoch) / epochs_drop))
    return lrate


lrate = LearningRateScheduler(step_decay)

# 3. 训练模型
model.compile(optimizer=Adam(learning_rate=0.0001), loss='mean_squared_error')  # 调整学习率


early_stopping = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)
reduce_lr = ReduceLROnPlateau(monitor='val_loss', factor=0.1, patience=3, verbose=1)

model.fit(X_train, y_train, epochs=50, batch_size=32, validation_data=(X_val, y_val),
          callbacks=[early_stopping, reduce_lr, lrate])

# 读取测试数据集
test_data = pd.read_csv('test_data.csv')

# 对测试集中的核苷酸序列进行与训练集相同的编码处理
test_sequences = tokenizer.texts_to_sequences(test_data['PR Seq'] + test_data['RT Seq'])
test_padded_sequences = pad_sequences(test_sequences, maxlen=max_sequence_length, padding='post')

# 使用模型进行预测
test_predictions = model.predict(test_padded_sequences)
test_predictions_virus_load = test_predictions[:, 0]
test_predictions_cd4_count = test_predictions[:, 1]

# 反归一化预测值
test_predictions_virus_load = scaler_virus_load.inverse_transform(test_predictions_virus_load.reshape(-1, 1)).flatten()
test_predictions_cd4_count = scaler_cd4_count.inverse_transform(test_predictions_cd4_count.reshape(-1, 1)).flatten()

# 将反归一化后的预测值添加到测试数据集（test_data）的新列中。
test_data['predicted_virus_load'] = test_predictions_virus_load
test_data['predicted_cd4_count'] = test_predictions_cd4_count
print(test_data.head())
# 使用均方误差（Mean Squared Error, MSE）来评估模型的预测性能。
mse_virus_load = mean_squared_error(test_data['VL-t0'], test_predictions_virus_load)
mse_cd4_count = mean_squared_error(test_data['CD4-t0'], test_predictions_cd4_count)

# 打印出病毒载量和CD4计数的均方误差。
print(f"病毒载量的均方误差（MSE）: {mse_virus_load}")
print(f"CD4计数的均方误差（MSE）: {mse_cd4_count}")

# 使用matplotlib库绘制预测值与实际值的对比图。
plt.figure(figsize=(12, 6))

# 绘制病毒载量的预测值与实际值的对比图。
plt.subplot(1, 2, 1)

# 绘制真实值，使用蓝色
plt.scatter(test_data['VL-t0'], test_data['VL-t0'], color='blue', alpha=0.5, label='Real Virus Load')

# 绘制预测值，使用红色
plt.scatter(test_data['VL-t0'], test_data['predicted_virus_load'], color='red', alpha=0.5, label='Predicted Virus Load')

plt.xlabel('Real Virus Load')
plt.ylabel('Predicted Virus Load')
plt.title('Virus Load Comparison')
plt.legend()  # 添加图例

# 绘制CD4计数的预测值与实际值的对比图。
plt.subplot(1, 2, 2)

# 绘制真实值，使用蓝色
plt.scatter(test_data['CD4-t0'], test_data['CD4-t0'], color='blue', alpha=0.5, label='Real CD4 Count')

# 绘制预测值，使用红色
plt.scatter(test_data['CD4-t0'], test_data['predicted_cd4_count'], color='red', alpha=0.5, label='Predicted CD4 Count')

plt.xlabel('Real CD4 Count')
plt.ylabel('Predicted CD4 Count')
plt.title('CD4 Count Comparison')
plt.legend()  # 添加图例

plt.tight_layout()
plt.show()

# 预测新序列
new_sequence = "NCTCTATTAGATACAGGAGCAGATGACACAGTATTAGAAGARATGGCTTTGCCAGGAAGATGGAAACCAAAAATGATAGGGGGAATTGGAGGTTTTATCAAAGTAAGACAGTATGATCAGATACTCATAGAAATYTGTGGACATAAAGCTATAGGTACAGTATTAGTAGGACCTACACCTGTCAACATAATTGGAAGAAATCTGTTGACTCAGATTGGTTGCACTTTAAATTTT CCTATTAGTCCTATTGAAACTGTACCAGTRAAATTAAAGCCAGGAATGGATGGCCCAAGAGTTAAACAATGGCCACTGACAGAAGAAAAAATAAAAGCCTTAGTAGAAATTTGTACAGAATTGGAAAAGGAMGGGAAAATTTCAAAAATTGGGCCTGAAAATCCGTACAATACTCCAATATTTGCCATAAAGAAAAAAGGCAGTGATAGATGGAGAAAATTAATGGATTTCAGAGAACTTAATAAGAAAACTCAAGACTTCTGGGAAGTTCAATTAGGRATACCACATCCCGCAGGGTTAAAAAAGAARAAATCAGTAACAGTACTAGATGTGGGTGATGCATATTTTTCAGTTCCCTTAGATAAAGACTTCAGGAAGTATACTGCATTCACCATACCTAGTATAAACAATGAGACACCAGGGATTAGATATCAGTACAATGTGCTGCCACAGGGATGGAAAGGATCACCAGCAATATTCCAATATAGCATGACAAAAATCTTAGAGCCTTTTAGAAAACAAAAYCCAGACATGGTTATCTATCAATACATGGATGATTTGTATGTAGGCTCTGAYTTAGAAATAGGGCAGCATAGAACAAAAATAGAGGAACTGAGACAACATCTGTGGARGTGGGGATTTTAYACACCAGAMCAAAAACATCAGAAAGAACCTCCATTCCTTTGGATGGGTTATGAACTCCATCCTGATAAATGGACAGTACAGCCTATAGTGCTGCCAGAAAAAGACAGCTGGACTGTCAATGACATACAGAAGTTAGTGGGAAAATTGAATTGGGCAAGTCAGATTTATGCAGGGATTAAAGTAAGGCAATTATGTAAACTCCTTAGGGGAACCAAAGCACTAACAGAAGTAGTACCACTAACAGAAGAAGCAGAACTAGAACTGGCAGAAAACAGGGAAATTCTAAAAGAACCAGTACATGGAGTGTATTATGACCCATCAAAAGACTTAATAGCAGAAATACAGAAACAGGGGCAAGGCCAATGGACATATCAAATTTATCAAGAGCCATTTAAAAATCTGAAAACAGGAAAATATGCAAGAATGAGGGGTACCCACACTAATGATGTAAAGCAATTAACAGAGGCAGTGCAAAAAATAGCCACAGAAAGCATAGTAATATGGGGAAAGACTCCTAAATTTAGACTACCCATACAAAGAGAAACATGGGACACATGGTGGACAGAGTATTGGCAGGCCACCTGGATTCCTGAGTGGGAGTTTGTCAATACCCCTCCCTTAGTGAAAYTATGGTAYCAGTTAGAGAAAGAACCCATAGTAGGAGCAGAAACTTTCTATGTAGATGGGGCAGCTAACAGGGAGACTAGATTAGGAAAAGCAGGATATGTTACTGACAGAGGAAGACAAAAAGTTGTCCCCCTAACTGACACAACAAATCAGAARACTGAGTTA"
combined_sequence = new_sequence  # 假设新序列已经包含了PR Seq和RT Seq，且以空格分隔
new_sequence_encoded = tokenizer.texts_to_sequences([combined_sequence])[0]
new_sequence_padded = pad_sequences([new_sequence_encoded], maxlen=max_sequence_length, padding='post')[0]
predicted = model.predict(np.array([new_sequence_padded]))
predicted_virus_load = scaler_virus_load.inverse_transform(predicted[0, 0].reshape(-1, 1))[0][0]
predicted_cd4_count = scaler_cd4_count.inverse_transform(predicted[0, 1].reshape(-1, 1))[0][0]

print(f"预测的病毒载量: {predicted_virus_load}, 预测的CD4计数: {predicted_cd4_count}")