package com.example.demo.service;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.model.ChatModel;
import org.springframework.stereotype.Service;

@Service
public class BedrockService {
	
    private ChatClient chatClient;
	
	public BedrockService(ChatModel chatModel) {
		this.chatClient = ChatClient.create(chatModel);
	}
	
	public String converse(String prompt) {
		return chatClient.prompt(prompt).call().content();
	}
}
