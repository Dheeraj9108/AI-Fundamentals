package com.ai.streaming.service;

import java.time.Duration;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.memory.ChatMemory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.codec.ServerSentEvent;
import org.springframework.stereotype.Service;

import reactor.core.publisher.Flux;

@Service
public class StreamingService {
	
	@Autowired 
	private ChatClient chatClient;

	public Flux<ServerSentEvent<String>> stream(String conversationId, String query){
		return chatClient.prompt()
				.user(query)
				.advisors(a->a.param(ChatMemory.CONVERSATION_ID, conversationId))
				.stream()
				.content()
				.timeout(Duration.ofMinutes(2))
				.take(Duration.ofMinutes(2))
				.map(chunk-> ServerSentEvent.<String>builder()
							.event("Token")
							.data(chunk)
							.build());
	}
	
}
