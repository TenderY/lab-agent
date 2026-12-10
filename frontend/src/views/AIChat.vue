<template>
    <div>
        <el-card>
            <template #header>
                <div style="font-size: 16px; font-weight: bold;">
                    <span>AI智能助手</span>
                </div>
            </template>

            <div 
                ref="chatContainerRef"
                style="
                height: 480px; 
                overflow-y: auto; 
                padding: 8px 4px; 
                background-color: #fafafa; 
                border-radius: 6px;">

                <div 
                    v-for="(msg,index) in messages" :key="index" 
                    :style="{display:'flex',
                        flexDirection:'column',
                        alignItems:msg.role === 'user' ? 'flex-end' : 'flex-start',
                        marginBottom:'12px'
                }">

                    <div :style="{maxWidth:'70%',
                            padding: '10px 12px', 
                            backgroundColor: msg.role === 'user' ? '#409EFF' : '#fff',
                            color:msg.role === 'user' ? '#fff' : '#333',
                            borderRadius:'8px',
                            lineHeight: '1.6',
                            boxShadow: '0 1px 2px rgba(0, 0, 0, 0.06)',
                            fontSize: '16px',
                    }"
                    v-html="formatMessage(msg.content)">
                    </div>
                    <div v-if="msg.status || msg.steps?.length" class="message-process">
                        <span v-if="msg.status">{{ msg.status }}</span>
                        <span
                            v-for="(step, stepIndex) in msg.steps"
                            :key="stepIndex"
                            :class="{
                                'process-step-done': step.done,
                                'process-step-error': step.error
                            }"
                        >
                            {{ step.label }}{{ step.done ? '：完成' : step.error ? '：未完成' : '…' }}
                        </span>
                    </div>
                </div>
            </div>

            <div style="margin-top: 12px; display: flex; gap: 8px; align-items: flex-end;">
                <el-input type="textarea" 
                    :rows="3" 
                    v-model="userInput"
                    placeholder="请输入消息" 
                    style="flex: 1;"
                    @keydown.enter.exact.prevent="sendMessage"
                    @keydown.enter.shift.stop
                    >
                </el-input>
                
                <el-button type="primary" :loading="loading" @click="sendMessage">发送</el-button>
            </div>

        </el-card>

    </div>
</template>
<script setup>

import { ref, reactive, nextTick } from 'vue';
import { streamChatApi } from '@/api/ai';
import { marked } from 'marked';
import DOMpurify from 'dompurify';


const messages = ref([
    { role: 'assistant', content: '您好，我是AI实验室智能助手，请问有什么可以帮您？' }
]);

const userInput = ref('');
const loading = ref(false);
const chatContainerRef = ref(null);

const scrollToBottom = async () => {
    await nextTick();
    const container = chatContainerRef.value;
    if (container) {
        container.scrollTo({
            top: container.scrollHeight,
            behavior: 'smooth',
        });
    }
};

const sendMessage = async () => {
    if (!userInput.value.trim()) return;

    if (loading.value) return; // 防止重复点击
    loading.value = true;

    // 添加用户消息
    messages.value.push({ role: 'user', content: userInput.value });
    const requestMessages = messages.value.map(({ role, content, reservation_confirmation_token }) => ({
        role,
        content,
        ...(reservation_confirmation_token ? { reservation_confirmation_token } : {}),
    }));
    const assistantMessage = reactive({ role: 'assistant', content: '', steps: [] });
    messages.value.push(assistantMessage);

    // 清空输入框
    userInput.value = '';

    await scrollToBottom();

    // 发送请求到后端
    try {
        await streamChatApi({ messages: requestMessages }, (event) => {
            if (event.type === 'status') {
                assistantMessage.status = event.message;
            } else if (event.type === 'tool_start') {
                assistantMessage.steps.push({ name: event.name, label: event.label, done: false });
            } else if (event.type === 'tool_end') {
                const step = [...assistantMessage.steps].reverse().find(
                    (item) => item.name === event.name && !item.done
                );
                if (step) step.done = true;
            } else if (event.type === 'token') {
                assistantMessage.content += event.content;
            } else if (event.type === 'done') {
                Object.assign(assistantMessage, event.message);
                assistantMessage.status = '';
            }
            scrollToBottom();
        });
    } catch (error) {
        console.error('发送消息失败:', error);
        assistantMessage.status = '';
        assistantMessage.steps.forEach((step) => {
            if (!step.done) step.error = true;
        });
        assistantMessage.content = assistantMessage.content
            ? `${assistantMessage.content}\n\n${error.message}`
            : `抱歉，${error.message || '消息发送失败，请稍后再试。'}`;
        await scrollToBottom();
    }finally {
        loading.value = false;
    } 
};

const formatMessage = (text) => {
    if (!text) return '';
    marked.setOptions({
        breaks: true,
        gfm: true,
    });
    const html = marked.parse(text);
    return DOMpurify.sanitize(html);
};


</script>

<style>
.message-process {
    display: flex;
    flex-direction: column;
    gap: 4px;
    margin: -6px 0 12px 8px;
    color: #909399;
    font-size: 13px;
}

.process-step-done {
    color: #67c23a;
}

.process-step-error {
    color: #f56c6c;
}

</style>