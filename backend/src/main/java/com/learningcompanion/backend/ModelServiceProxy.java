package com.learningcompanion.backend;

import java.util.Map;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

/** 代理调用 Python 模型服务（http://127.0.0.1:8000）。 */
@Service
public class ModelServiceProxy {

    private final RestTemplate rest = new RestTemplate();

    @Value("${model.service.url:http://127.0.0.1:8000}")
    private String modelServiceUrl;

    public String get(String path) {
        ResponseEntity<String> resp = rest.getForEntity(modelServiceUrl + path, String.class);
        return resp.getBody();
    }

    public String post(String path, Map<String, Object> body) {
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_JSON);
        HttpEntity<Map<String, Object>> req = new HttpEntity<>(body, headers);
        ResponseEntity<String> resp = rest.postForEntity(modelServiceUrl + path, req, String.class);
        return resp.getBody();
    }
}
