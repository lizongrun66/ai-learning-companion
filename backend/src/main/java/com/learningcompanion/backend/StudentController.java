package com.learningcompanion.backend;

import java.util.Map;

import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api")
public class StudentController {

    private final ModelServiceProxy proxy;

    public StudentController(ModelServiceProxy proxy) {
        this.proxy = proxy;
    }

    @GetMapping("/students")
    public String listStudents() {
        return proxy.get("/api/students");
    }

    @GetMapping("/students/{id}/mastery")
    public String mastery(@PathVariable int id) {
        return proxy.get("/api/students/" + id + "/mastery");
    }

    @PostMapping("/students/{id}/record")
    public String record(@PathVariable int id, @RequestBody Map<String, Object> body) {
        return proxy.post("/api/students/" + id + "/record", body);
    }

    @PostMapping("/answer")
    public String answer(@RequestBody Map<String, Object> body) {
        return proxy.post("/api/answer", body);
    }
}
