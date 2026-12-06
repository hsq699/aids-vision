import math
import matplotlib.pyplot as plt
from keras.callbacks import EarlyStopping, ReduceLROnPlateau
from keras.callbacks import LearningRateScheduler
from keras.models import Sequential
from keras.optimizers import Adam
from keras.preprocessing.sequence import pad_sequences
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.preprocessing.text import Tokenizer
import os
import tensorflow as tf
from tensorflow import keras
import joblib
import numpy as np
import pandas as pd
from keras.callbacks import EarlyStopping, ReduceLROnPlateau, LearningRateScheduler
from keras.layers import Embedding, LSTM, Dense, Dropout, Bidirectional, Conv1D, MaxPooling1D, Flatten
from keras.models import Sequential
from keras.optimizers import Adam
from keras.preprocessing.sequence import pad_sequences
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.models import load_model, save_model
import tensorflow as tf
from keras.layers import Conv1D, MaxPooling1D, Flatten

_MODEL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model')
def _train():

    # ------------训练模型----------------

    # 1. 数据预处理
    data = pd.read_csv('training_data.csv')

    # 清洗数据：将 NaN 替换为特殊标记，并确保两列都是字符串类型
    data['PR Seq'] = data['PR Seq'].fillna('N')
    data['RT Seq'] = data['RT Seq'].fillna('N')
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
    virus_load_scaled = scaler_virus_load.fit_transform(data[['VL-t0']].values)

    y = virus_load_scaled

    # 划分数据集
    X_train, X_val, y_train, y_val = train_test_split(padded_sequences, y, test_size=0.2, random_state=42)

    # 2. 构建RNN模型
    model = Sequential()
    model.add(Embedding(input_dim=len(tokenizer.word_index) + 1, output_dim=100))
    model.add(Bidirectional(LSTM(128, return_sequences=True)))
    model.add(LSTM(64))
    model.add(Dropout(0.5))
    model.add(Dense(64, activation='relu'))
    model.add(Dense(1, activation='linear'))  # 修改输出层为1个单元，对应病毒载量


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
    # 保存RNN模型为Keras原生格式
    model.save('rnn_model.keras')  # 保存为Keras原生格式


    # 读取测试数据集
    test_data = pd.read_csv('test_data.csv')

    # 对测试集中的核苷酸序列进行与训练集相同的编码处理
    test_sequences = tokenizer.texts_to_sequences(test_data['PR Seq'] + test_data['RT Seq'])
    test_padded_sequences = pad_sequences(test_sequences, maxlen=max_sequence_length, padding='post')

    # 使用模型进行预测
    test_predictions = model.predict(test_padded_sequences)
    test_predictions_virus_load = test_predictions.flatten()  # 因为输出层只有一个单元，所以直接flatten

    # 反归一化预测值
    test_predictions_virus_load = scaler_virus_load.inverse_transform(test_predictions_virus_load.reshape(-1, 1)).flatten()

    # 将反归一化后的预测值添加到测试数据集（test_data）的新列中。
    test_data['predicted_virus_load'] = test_predictions_virus_load

    print(test_data['predicted_virus_load'])

    # 使用均方误差（Mean Squared Error, MSE）来评估模型的预测性能。
    mse_virus_load = mean_squared_error(test_data['VL-t0'], test_predictions_virus_load)

    # 打印出病毒载量的均方误差。
    print(f"病毒载量的均方误差（MSE）: {mse_virus_load}")
    # 假设响应者状态存储在'Responder_Status'列中
    data['Responder_Status'] = data['Resp'].astype(int)  # 确保状态是整数类型



    # 构建CNN模型
    model_cnn = Sequential()
    model_cnn.add(Embedding(input_dim=len(tokenizer.word_index) + 1, output_dim=128, input_length=max_sequence_length))
    model_cnn.add(Conv1D(filters=64, kernel_size=5, activation='relu'))
    model_cnn.add(MaxPooling1D(pool_size=4))
    model_cnn.add(Flatten())
    model_cnn.add(Dense(64, activation='relu'))
    model_cnn.add(Dense(1, activation='sigmoid'))  # 二分类问题使用sigmoid激活函数

    # 编译模型
    model_cnn.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    # 划分数据集（如果之前没有划分的话）
    X_train, X_val, y_train, y_val = train_test_split(padded_sequences, data['Responder_Status'], test_size=0.2,
                                                      random_state=42)

    # 训练模型
    model_cnn.fit(X_train, y_train, epochs=10, batch_size=32, validation_data=(X_val, y_val))
    # 评估模型
    loss, accuracy = model_cnn.evaluate(X_val, y_val)
    print(f'Validation Loss: {loss}, Validation Accuracy: {accuracy}')
    # 保存CNN模型为Keras原生格式
    model_cnn.save('cnn_model.keras')  # 保存为Keras原生格式

    # 保存Tokenizer和Scaler
    joblib.dump(tokenizer, 'tokenizer.joblib')
    joblib.dump(scaler_virus_load, 'scaler_virus_load.joblib')


if __name__ == '__main__':
    _train()

# --------------预测--------------------


def virus_prediction(csv_file_path):
    # 读取CSV文件
    new_data = pd.read_csv(csv_file_path)

    # 清洗数据
    new_data['PR Seq'] = new_data['PR Seq'].fillna('N')
    new_data['RT Seq'] = new_data['RT Seq'].fillna('N')
    new_data['PR Seq'] = new_data['PR Seq'].astype(str)
    new_data['RT Seq'] = new_data['RT Seq'].astype(str)

    # 加载Tokenizer和Scaler
    tokenizer = joblib.load(os.path.join(_MODEL_DIR, 'tokenizer.joblib'))
    scaler_virus_load = joblib.load(os.path.join(_MODEL_DIR, 'scaler_virus_load.joblib'))

    # 数据预处理
    new_texts = new_data['PR Seq'] + ' ' + new_data['RT Seq']
    new_sequences = tokenizer.texts_to_sequences(new_texts)
    max_sequence_length = 1000  # 假设这是之前设置的最大序列长度
    new_padded_sequences = pad_sequences(new_sequences, maxlen=max_sequence_length, padding='post', truncating='post')

    # 加载RNN模型
    rnn_model = tf.keras.models.load_model(os.path.join(_MODEL_DIR, 'rnn_model.keras'))

    # 加载CNN模型
    cnn_model = tf.keras.models.load_model(os.path.join(_MODEL_DIR, 'cnn_model.keras'))

    # 预测病毒载量
    predicted_virus_loads = rnn_model.predict(new_padded_sequences)
    predicted_virus_loads_inverse = scaler_virus_load.inverse_transform(predicted_virus_loads)

    # 将预测结果添加到新数据中
    new_data['predicted_virus_load'] = predicted_virus_loads_inverse.flatten()

    # 预测响应者状态
    predicted_responder_statuses = cnn_model.predict(new_padded_sequences)
    predicted_responder_statuses = np.round(predicted_responder_statuses)

    # 将预测结果添加到新数据中
    new_data['predicted_responder_status'] = predicted_responder_statuses

    return predicted_virus_loads_inverse, predicted_responder_statuses




