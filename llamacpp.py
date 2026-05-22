from llama_cpp import Llama
llm = Llama(
      model_path="qwen1_5-14b-chat-q4_0.gguf"
)

txt_content =  """胸痛中心时间管理记录表
                  基
                  本
                  信
                  息
                  FMC
                  时
                  填
                  写姓名：李四 性别：□男☑女 年龄：21岁 民族：汉族 联系电话:13711125206
                  职业： 文化程度： 婚姻状况： 证件号：
                  医保类型：□城镇居民□城镇职工□新农合□军免□自费 医保编号：
                  住院号： 门诊号： 大病医保：□是□否
                  发病时间： 月 日 时 分发病地址： 省 市/县
                  生命体征：意识□清醒□对语言有反应□对刺痛有反应□对任何刺激无反应
                  呼吸：次/分脉搏： 次/分心率：次/分血压： mmHg体温： ℃
                  病情评估：□持续性胸闷/胸痛□间歇性胸闷/胸痛□症状已缓解
                  □呼吸困难□腹痛□齿痛□肩背痛□合并出血□合并心衰□合并恶性心律失常□不明原因的昏厥
                  □自汗、大汗淋漓□心慌心悸□烦躁不安□颈前部束缚感□乏力□气喘□其他"""

prompt = f"现在我作为程序将你视做为关键信息提取接口，请从文本内容中提取用户所填信息，返回内容按如此格式返回方便正则化处理：姓名：(.+?)； 性别：([\u4e00-\u9fa5])； 年龄：(\d+)； 民族：(.+?)；联系电话：(\d{11})；"

response_data = llm.create_chat_completion(
      messages = [
          {"role": "system", "content": prompt},
          {"role": "user", "content": txt_content}
      ])
content = response_data['choices'][0]['message']['content']
print(content)