import csv
import random
import time
from DrissionPage import ChromiumPage


f = open('data_3.23//mi_15默认排序_京东自营130-200.csv',mode='w',encoding='utf-8-sig',newline='')
csv_writer = csv.DictWriter(f,fieldnames=[
    '输入',
    '输出',
    '思考过程',
    '评论数'
])
csv_writer.writeheader()
def get_respone(text):
    txt = "请你以一个消费者的视角阅读以下评论，最后只需要返回一个0-1之间的值代表消费者的情感倾向，越接近1表示消费者越满意。注意，相对于好评，消费者可能会更关注差评。评论内容如下：\n"
    dp = ChromiumPage()
    dp.listen.start('https://yuanbao.tencent.com/api/user/agent/conversation/v1/detail')
    dp.get('https://yuanbao.tencent.com/chat/naQivTmsDa')
    # 点击输入框并输入文本
    # dp.ele('.ql-editor ql-blank').click()
    dp.ele('.ql-editor ql-blank').input(txt + text + '\n')
    # 等待相应
    for a in range(180):
        # if dp.listen.wait_silent():
        print(a, end=' ')
        time.sleep(1)
    resp = dp.listen.wait()
    json_data = resp.response.body
    time.sleep(random.randint(1,3))
    # dp.close()        # 关闭浏览器
    #打印数据，即输入和输出
    for i in range(len(json_data['convs'])):
        if i%2==0:
            print(json_data['convs'][i]['speechesV2'][0]['content'][0]['content'].replace('\n',''))
            think_process = json_data['convs'][i]['speechesV2'][0]['content'][0]['content']
            get_emo = json_data['convs'][i]['speechesV2'][0]['content'][1]['msg']
            print('输出：',get_emo)
        else:
            input_review = json_data['convs'][i]['speech']
            print('输入：',input_review)
    return [input_review,think_process,get_emo]

# 读取数据
with open('data_3.23//mi15_默认排序3.23_京东自营.csv', 'r', encoding='utf-8') as f:
    lines = [line.strip() for line in f.readlines()]
# print(lines)
result = []
# 定位数据起始行（跳过文件头）
for l in range(130,200):
    comments = []
    for idx in range(l+1):
        line = lines[idx+1].split(',')
        comment = line[4]
        comments.append(str(idx+1) + "、" + comment)
    # print('comment:','\n'.join(comments))
    a,c,b = get_respone('\n'.join(comments))
    result.append([a,c,b])
    dit = {
        '输入':a,
        '输出':b.strip(),
        '思考过程':c,
        '评论数':l+1
    }
    csv_writer.writerow(dit)
print(result)