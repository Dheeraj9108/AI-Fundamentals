package com.example.demo.controller;

import org.springframework.http.HttpStatus;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.example.demo.service.BedrockService;

@RestController
public class BedrockController {

	@Autowired
	private BedrockService bedrockService;
	
	@GetMapping("/chat")
	public ResponseEntity<String> converse(@RequestParam String prompt) {
		return ResponseEntity.status(HttpStatus.OK).body(bedrockService.converse(prompt));
	}
	
}
