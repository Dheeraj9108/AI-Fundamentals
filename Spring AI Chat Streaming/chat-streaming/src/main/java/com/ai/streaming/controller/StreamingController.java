package com.ai.streaming.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.MediaType;
import org.springframework.http.codec.ServerSentEvent;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.ai.streaming.service.StreamingService;

import reactor.core.publisher.Flux;

@RestController
@RequestMapping("/api/ai")
public class StreamingController {
	
	@Autowired
	private StreamingService streamingService;
	
	@GetMapping(value = "/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
	public Flux<ServerSentEvent<String>> getMethodName(@RequestParam String coversationId, @RequestParam String query) {
		return streamingService.stream(coversationId, query);
	}
	
}
