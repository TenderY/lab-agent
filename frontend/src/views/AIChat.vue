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
                        justifyContent:msg.role === 'user' ? 'flex-end' : 'flex-start',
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

import { ref, nextTick } from 'vue';
import { chatApi } from '@/api/ai';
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

    // 清空输入框
    userInput.value = '';

    await scrollToBottom();

    // 发送请求到后端
    try {
        const response = await chatApi({messages: messages.value});
        if(response.code === 200){
            messages.value.push(response.data);
            await scrollToBottom();
        }
    } catch (error) {
        console.error('发送消息失败:', error);
        messages.value.push({ role: 'assistant', content: '抱歉，消息发送失败，请稍后再试。' });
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

</style>