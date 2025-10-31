# Quiz Bot 

> [!NOTE]
>
> lick: [server 端](https://github.com/21ess/acgccb-animemaster)

## 项目目标

作为一个 Quiz Bot，选择 Telegram 作为第一个实现平台。设计灵感来源于[anime-character](https://anime-character-guessr.netlify.app/)，设计初衷是希望无需网页启动，直接利用 WeChat Telegram 等聊天直接进行游戏，且问题不再局限于动漫人物。


目标：支持用户自定义的 Quiz 题目，指定 Tag，Air_Date 等属性后，基于大语言模型直接生成问题。后续考虑支持 RAG 对问题数据库进行内容检索。

## 项目架构

当前项目是与用户交互的 Bot 层

![image-20251031152453864](https://txcould-image-1318385221.cos.ap-nanjing.myqcloud.com/image/image-20251031152453864.png)

> [!WARNING]
>
> 当前仅支持 telegram，后续考虑策略模式(Strategy)+ 有限状态机来实现跨平台的扩展能力。

## 主要功能和模块



## 启动流程

### Configuration

- telegram

  1. 申请一个Bot Token

  2. 复制 .env.example 文件

     ```she
     cp .env.example .env
     ```

  3. 修改 BOT_TOKEN 即可

利用 .env 文件存储环境变量
