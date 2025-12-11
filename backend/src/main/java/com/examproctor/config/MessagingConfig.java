package com.examproctor.config;

import org.springframework.amqp.core.Queue;
import org.springframework.amqp.rabbit.connection.ConnectionFactory;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.amqp.support.converter.Jackson2JsonMessageConverter;
import org.springframework.amqp.support.converter.MessageConverter;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class MessagingConfig {

    public static final String VIDEO_CHUNK_QUEUE = "video.chunks";
    public static final String PROCTORING_EVENTS_QUEUE = "proctoring.events";
    public static final String INCIDENTS_QUEUE = "incidents";

    @Bean
    public Queue videoChunkQueue() {
        return new Queue(VIDEO_CHUNK_QUEUE, true);
    }

    @Bean
    public Queue proctoringEventsQueue() {
        return new Queue(PROCTORING_EVENTS_QUEUE, true);
    }

    @Bean
    public Queue incidentsQueue() {
        return new Queue(INCIDENTS_QUEUE, true);
    }

    @Bean
    public MessageConverter jsonMessageConverter() {
        return new Jackson2JsonMessageConverter();
    }

    @Bean
    public RabbitTemplate rabbitTemplate(ConnectionFactory connectionFactory) {
        RabbitTemplate template = new RabbitTemplate(connectionFactory);
        template.setMessageConverter(jsonMessageConverter());
        return template;
    }
}
